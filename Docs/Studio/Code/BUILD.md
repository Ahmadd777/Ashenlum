# A fresh Ashenlum.exe: everything ready, not run (ميرا, 2027-01-02)
Only when سلمى says this version is fit for the user. About 810 MB, 187 GB are free. His game stands in `C:\Users\user\Ashenlum-Test` and is **not touched**: the new one goes beside it, into `Ashenlum-Next`.

1. Editor is ours, play mode off, all committed, `MainMenu` open and nothing unsaved (the build refuses otherwise). Bake the map if a place changed.
2. RunCommand, title "Build beside his game":
```csharp
using System.Linq; using UnityEditor; using UnityEngine;
internal class CommandScript : IRunCommand {
    static void Go() {
        EditorApplication.update -= Go;
        var o = new BuildPlayerOptions {
            // The two try-outs that no door leads to stay out.
            scenes = EditorBuildSettings.scenes.Where(s => s.enabled && !s.path.EndsWith("/Cave.unity") && !s.path.EndsWith("/Wax.unity")).Select(s => s.path).ToArray(),
            locationPathName = "C:/Users/user/Ashenlum-Next/Ashenlum.exe", target = BuildTarget.StandaloneWindows64, options = BuildOptions.Development };
        var d = BuildPipeline.BuildPlayer(o).summary;
        Debug.Log($"[BUILD] {d.result}: {o.scenes.Length} scenes, {d.totalErrors} errors, {d.totalTime.TotalSeconds:0} s");
    }
    public void Execute(ExecutionResult result) { EditorApplication.update += Go; }
}
```
   Wait for the line `[BUILD]` in Editor.log. `git status ProjectSettings` must stay clean.
3. `bash Tools/watch/saves.sh keep`. Then `Ashenlum.exe -tour` (every place loads, 0 errors), `-throat` (falls with the real clock), `-walk`. Read `Player.log` in the save folder.
4. What the bench cannot show, because it has no real clock: New Game to the first step without black, and how smooth it runs. By hand in the window only after the user wrote that I may use his screen. Otherwise say that this was not seen.
5. `saves.sh back`, sizes 2388 and 266 bytes.
6. Tell the user where it is. His old folder is exchanged or removed only when he says so.

Not in this build: sign-in to Steam, a version number of its own (`bundleVersion` is 1.0), a build without the word "Development Build" in the corner (the menu "Make the Windows game" makes that one; it has no `-tour`).
