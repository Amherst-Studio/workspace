using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

// Builds the game on URP. The materials in Resources are finished assets; nothing is made here except the project settings
// and the light scene, which are both safe to repeat. Converted town cells go into the build as scenes of their own.
public static class BuildAmherst {
    const string MainScene="Assets/Amherst.unity";
    [MenuItem("Amherst/Build for Apple Silicon")]
    public static void Mac(){
        var scenes=Ready();
        bool preview=Environment.GetEnvironmentVariable("AMHERST_PREVIEW")=="bridges";
        var options=BuildOptions.CompressWithLz4;
        if(Environment.GetEnvironmentVariable("AMHERST_TRACE")=="1"){
            if(!preview)throw new BuildFailedException("Use a preview player for the state trace");
            options|=BuildOptions.Development;
        }
        var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
            scenes=scenes,
            locationPathName=Path.GetFullPath(preview?"../Amherst Bridges.app":"../Amherst.app"),
            target=BuildTarget.StandaloneOSX,options=options
        });
        Debug.Log($"AMHERST build {report.summary.result}, {report.summary.totalSize/1048576} MiB, {report.summary.totalTime.TotalSeconds:F1} s");
        if(report.summary.result!=BuildResult.Succeeded)throw new BuildFailedException("Mac build failed");
    }
    internal static string[] Ready(){
        Amherst.Town.UrpSetup.Apply();
        if(!File.Exists("Assets/Town/Light/Light.unity"))Amherst.Town.LightSetup.Apply();
        PlayerSettings.defaultScreenWidth=1920;PlayerSettings.defaultScreenHeight=1080;PlayerSettings.enableFrameTimingStats=true;
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(MainScene,true)};
        AssetDatabase.SaveAssets();
        return EditorBuildSettings.scenes.Where(s=>s.enabled).Select(s=>s.path).ToArray();
    }
    // For the build queue (tools/bake.sh): builds and closes Unity.
    public static void Lab(){
        try{Mac();EditorApplication.Exit(0);}catch(Exception e){Debug.LogException(e);Debug.Log("AMHERST build FAILED");EditorApplication.Exit(1);}
    }
}
