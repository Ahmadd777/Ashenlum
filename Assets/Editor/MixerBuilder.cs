using System;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEngine;
using UnityEngine.Audio;

// A fight added up to nearly twice full scale and was cut off. Three dB less in front of everything and a compressor behind it
// (Docs/Studio/Sound/HANDOFF.md). The three faders of the settings menu are not touched. Unity only offers this in its window, so it is asked for by name.
public static class MixerBuilder {
    private const BindingFlags Any = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;

    [MenuItem("Ashenlum/Mixer: head room")]
    public static void Build() {
        var mixer = AssetDatabase.LoadAssetAtPath<AudioMixer>("Assets/Sound/AudioMixer.mixer");
        Type of = mixer.GetType();
        object shot = of.GetProperty("TargetSnapshot", Any).GetValue(mixer);
        object master = of.GetProperty("masterGroup", Any).GetValue(mixer);
        Type group = master.GetType();
        PropertyInfo children = group.GetProperty("children", Any);
        var below = (Array)children.GetValue(master);
        if (below.Cast<UnityEngine.Object>().Any(g => g.name == "All")) { Debug.Log("[MIXER] is done already"); return; }

        object all = Call(mixer, "CreateNewGroup", "All", false);
        children.SetValue(all, below);
        Array one = Array.CreateInstance(group, 1);
        one.SetValue(all, 0);
        children.SetValue(master, one);
        Call(all, "SetValueForVolume", mixer, shot, -3f);

        Type effect = of.Assembly.GetType("UnityEditor.Audio.AudioMixerEffectController");
        object press = Activator.CreateInstance(effect, "Compressor");
        Call(press, "PreallocateGUIDs");
        AssetDatabase.AddObjectToAsset((UnityEngine.Object)press, mixer);
        ((UnityEngine.Object)press).hideFlags = HideFlags.HideInHierarchy;
        int last = ((Array)group.GetProperty("effects", Any).GetValue(master)).Length;
        Call(master, "InsertEffect", press, last);
        foreach ((string name, float value) in new[] { ("Threshold", -10f), ("Attack", 10f), ("Release", 100f), ("Make up gain", 0f) }) Call(press, "SetValueForParameter", mixer, shot, name, value);

        EditorUtility.SetDirty(mixer);
        AssetDatabase.SaveAssets();
        Debug.Log("[MIXER] head room and compressor are in");
    }

    private static object Call(object on, string name, params object[] with) =>
        on.GetType().GetMethods(Any).First(m => m.Name == name && m.GetParameters().Length == with.Length).Invoke(on, with);
}
