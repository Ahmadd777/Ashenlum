using System.Collections.Generic;
using UnityEngine;

// A chimney or a mast a thief can sit on with what he took.
public class Perch : MonoBehaviour {
    public static readonly List<Perch> All = new();

    private void OnEnable() => All.Add(this);
    private void OnDisable() => All.Remove(this);
}
