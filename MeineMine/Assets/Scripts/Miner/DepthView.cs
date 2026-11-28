using TMPro;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the depth of the miner in the HUD</summary>
    public class DepthView : MonoBehaviour
    {
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Depth of the miner in blocks, for example 82")]
        [SerializeField] private TMP_Text _value;

        // The depth on the text, the miner never gets above the surface -> -1 makes the first LateUpdate draw it
        private int _depth = -1;

        // The miner announces no movement -> the view reads the depth after it has moved in Update.
        // The world is filled in Start of WorldGeneration -> the depth is read no sooner than here.
        private void LateUpdate()
        {
            if (_movement.Depth != _depth)
            {
                _depth = _movement.Depth;
                _value.text = _depth.ToString();
            }
        }
    }
}
