using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.Rendering;

// The Windows player. Content preparation is the Mac build's own; only the target differs.
//   unity run . --editor-version 6000.7.0f1 -- -executeMethod BuildWindows.Player
// scripts/windows-test runs this and then puts back the tracked files the Editor rewrites.
public static class BuildWindows
{
    const BuildTarget Target=BuildTarget.StandaloneWindows64;
    // Relative to the project and outside the repository. AMHERST_BUILD names another folder, for a second build at the same time.
    static string Output=>(System.Environment.GetEnvironmentVariable("AMHERST_BUILD")??"../_builds/windows")+"/Amherst.exe";

    [MenuItem("Amherst/Build for Windows")]
    public static void Player(){
        bool staticBatching=PlayerSettings.GetStaticBatchingForPlatform(Target);
        bool defaultApis=PlayerSettings.GetUseDefaultGraphicsAPIs(Target);
        var apis=PlayerSettings.GetGraphicsAPIs(Target);
        var backend=PlayerSettings.GetScriptingBackend(NamedBuildTarget.Standalone);
        BuildReport report;
        try{
            var scenes=BuildAmherst.Ready();
            PlayerSettings.SetStaticBatchingForPlatform(Target,false);
            PlayerSettings.SetUseDefaultGraphicsAPIs(Target,false);
            PlayerSettings.SetGraphicsAPIs(Target,new[]{GraphicsDeviceType.Direct3D12,GraphicsDeviceType.Direct3D11});
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone,ScriptingImplementation.Mono2x);
            report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
                scenes=scenes,locationPathName=Path.GetFullPath(Output),
                target=Target,options=BuildOptions.CompressWithLz4
            });
        }finally{
            PlayerSettings.SetStaticBatchingForPlatform(Target,staticBatching);
            PlayerSettings.SetGraphicsAPIs(Target,apis);
            PlayerSettings.SetUseDefaultGraphicsAPIs(Target,defaultApis);
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone,backend);
            AssetDatabase.SaveAssets();
        }
        Debug.Log($"AMHERST build {report.summary.result}, {report.summary.totalSize/1048576} MiB, {report.summary.totalTime.TotalSeconds:F1} s");
        if(report.summary.result!=BuildResult.Succeeded)throw new BuildFailedException("Windows build failed");
    }
}
