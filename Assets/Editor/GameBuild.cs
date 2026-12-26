using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.SceneManagement;

// The game as a player gets it. It is written outside the project, so neither git nor OneDrive carries it.
public static class GameBuild {
    [MenuItem("Ashenlum/Make the Windows game")]
    public static void Windows() => Make("Ashenlum-Build", BuildOptions.None);

    // The same game with BuildTour inside: run it with -tour and read Player.log.
    [MenuItem("Ashenlum/Make the test game")]
    public static void Test() => Make("Ashenlum-Test", BuildOptions.Development);

    private static void Make(string folder, BuildOptions kind) {
        // Unity would ask what to do with it, and with nobody at the desk the whole editor waits for the answer.
        for (int i = 0; i < SceneManager.sceneCount; i++) {
            if (!SceneManager.GetSceneAt(i).isDirty) continue;
            Debug.LogError($"[BUILD] not started: {SceneManager.GetSceneAt(i).name} has changes that are not saved");
            return;
        }
        var options = new BuildPlayerOptions {
            scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
            locationPathName = System.IO.Path.Combine(System.Environment.GetFolderPath(System.Environment.SpecialFolder.UserProfile), folder, "Ashenlum.exe"),
            target = BuildTarget.StandaloneWindows64,
            options = kind,
        };
        BuildSummary done = BuildPipeline.BuildPlayer(options).summary;
        Debug.Log($"[BUILD] {done.result}: {options.scenes.Length} scenes, {done.totalSize / 1048576} MB, {done.totalErrors} errors, {done.totalWarnings} warnings, {done.totalTime.TotalSeconds:0} s, {options.locationPathName}");
    }
}
