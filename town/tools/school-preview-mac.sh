#!/bin/bash
# Package the solo rehearsal from a signed, test-enabled Amherst lab build.
# Keep the original app untouched. This preview has its own persistent profile.
set -euo pipefail
src=${1:?path to built lab app}
out=${2:?new .app path}
[[ "$out" = *.app && ! -e "$out" ]] || { echo 'Choose an unused .app path' >&2; exit 1; }
data="$src/Contents/Resources/Data"
test -s "$data/StreamingAssets/Amherst/schoolbus.bin"
test -s "$data/StreamingAssets/Amherst/Squad.mp4"
test -s "$data/Managed/Assembly-CSharp.dll"
codesign --verify --deep "$src"
cp -cR "$src" "$out"
info="$out/Contents/Info.plist"
plutil -replace CFBundleIdentifier -string local.amherst.afterschool "$info"
plutil -replace CFBundleName -string 'Amherst After School' "$info"
plutil -replace CFBundleExecutable -string 'AfterSchool' "$info"
clang -Wall -Werror -O2 -x c -o "$out/Contents/MacOS/AfterSchool" - <<'C'
#include <mach-o/dyld.h>
#include <limits.h>
#include <stdlib.h>
#include <unistd.h>
#include <stdio.h>
#include <string.h>
#include <errno.h>
#include <sys/stat.h>
int main(int argc, char **argv) {
    char path[PATH_MAX], profile[PATH_MAX], log[PATH_MAX];
    uint32_t length = sizeof(path);
    if (_NSGetExecutablePath(path,&length)) return 1;
    char *name = strrchr(path,'/');
    if (!name || strlen(name+1)<strlen("Amherst")) return 1;
    strcpy(name+1,"Amherst");
    const char *home = getenv("HOME");
    if (!home || !*home) return 1;
    int check = argc==2 && strcmp(argv[1],"-schoolCheck")==0;
    const char *test = check ? getenv("AMHERST_OUTPUT") : NULL;
    if (check && (!test || !*test)) return 1;
    int n = check ? snprintf(profile,sizeof(profile),"%s",test) :
        snprintf(profile,sizeof(profile),"%s/Library/Application Support/GTA Amherst Preview",home);
    if (n<0 || n>=(int)sizeof(profile)) return 1;
    if (mkdir(profile,0700) && errno!=EEXIST) return 1;
    if (setenv("AMHERST_OUTPUT",profile,1)) return 1;
    if (snprintf(log,sizeof(log),"%s/game.log",profile) >= (int)sizeof(log)) return 1;
    execl(path,path,"-amherstTest","-detail","-shotTour","-afterSchool","-force-metal",
          "-screen-fullscreen","0","-screen-width",check?"1920":"1440","-screen-height",check?"1080":"810","-logFile",log,
          check ? "-schoolCheck" : (char*)NULL,(char*)NULL);
    perror("Amherst");
    return 1;
}
C
codesign --force --deep --sign - "$out"
codesign --verify --deep --strict "$out"
printf 'Preview ready at %s\n' "$out"
