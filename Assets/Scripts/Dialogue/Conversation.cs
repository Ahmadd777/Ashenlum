using UnityEngine;

[CreateAssetMenu(fileName = "New Conversation", menuName = "Ashenlum/Conversation")]
public class Conversation : ScriptableObject {
    public string speakerName;

    // How the speaker sounds. None is for signs and gravestones.
    public SoundId voice;

    [TextArea(2, 5)]
    public string[] sentences;
}
