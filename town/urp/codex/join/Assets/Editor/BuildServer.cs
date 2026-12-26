using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

// The Linux server for co-op, with its Docker files beside it (Server/README.md).
//   unity run . --editor-version 6000.7.0f1 -- -executeMethod BuildServer.Linux
public static class BuildServer
{
    const string Folder="../_builds/server"; // relative to the project: outside the repository

    [MenuItem("Amherst/Build the Linux server")]
    public static void Linux(){
        string to=Path.GetFullPath(Folder);
        var backend=PlayerSettings.GetScriptingBackend(NamedBuildTarget.Server);
        BuildReport report;
        try{
            var scenes=BuildAmherst.Ready();
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Server,ScriptingImplementation.Mono2x);
            report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
                scenes=scenes,locationPathName=Path.Combine(to,"game","AmherstServer.x86_64"),
                target=BuildTarget.StandaloneLinux64,subtarget=(int)StandaloneBuildSubtarget.Server,options=BuildOptions.CompressWithLz4
            });
        }finally{
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Server,backend);
            AssetDatabase.SaveAssets();
        }
        Debug.Log($"AMHERST server build {report.summary.result}, {report.summary.totalSize/1048576} MiB, {report.summary.totalTime.TotalSeconds:F1} s");
        if(report.summary.result!=BuildResult.Succeeded)throw new BuildFailedException("Server build failed");
        // Unix line ends whatever the checkout has: the entrypoint would not start with others.
        foreach(var name in new[]{"Dockerfile","entrypoint.sh","docker-compose.yml","README.md"})
            File.WriteAllText(Path.Combine(to,name),File.ReadAllText(Path.Combine("Server",name)).Replace("\r\n","\n"));
        File.WriteAllText(Path.Combine(to,".dockerignore"),"*_DoNotShip\n*_BackUpThisFolder_ButDontShipItWithYourGame\n.env\n");
    }
}
