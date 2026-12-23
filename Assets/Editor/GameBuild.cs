using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

// The game as a player gets it. It is written outside the project, so neither git nor OneDrive carries it.
public static class GameBuild {
    private static string Folder => System.IO.Path.Combine(System.Environment.GetFolderPath(System.Environment.SpecialFolder.UserProfile), "Ashenlum-Build");

    [MenuItem("Ashenlum/Make the Windows game")]
    public static void Windows() {
        var options = new BuildPlayerOptions {
            scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
            locationPathName = System.IO.Path.Combine(Folder, "Ashenlum.exe"),
            target = BuildTarget.StandaloneWindows64,
        };
        BuildSummary done = BuildPipeline.BuildPlayer(options).summary;
        Debug.Log($"[BUILD] {done.result}: {options.scenes.Length} scenes, {done.totalSize / 1048576} MB, {done.totalErrors} errors, {done.totalWarnings} warnings, {done.totalTime.TotalSeconds:0} s, {options.locationPathName}");
    }
}
