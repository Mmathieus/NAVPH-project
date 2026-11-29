using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Flickers the torch light in the adit of the menu by brightness only, as LightingView flickers torches in the game</summary>
    public class TorchFlicker : MonoBehaviour
    {
        [Tooltip("The adit without the light of each torch over the lit background, Unlit_0 and Unlit_1")]
        [SerializeField] private Image[] _unlit;
        [Tooltip("Share of brightness a torch loses at the deepest flicker, the same as in LightingView")]
        [SerializeField] private float _flickerDepth = 0.08f;
        [Tooltip("Speed of the flicker, higher flickers faster, the same as in LightingView")]
        [SerializeField] private float _flickerSpeed = 4f;

        // Unscaled time -> the torches flicker on under the end screen too, the background is not the game
        private void Update()
        {
            for (int i = 0; i < _unlit.Length; i++)
            {
                // The unlit adit shows through by the share of brightness lost, each torch has its own row of the noise
                Color color = _unlit[i].color;
                color.a = _flickerDepth * Mathf.PerlinNoise(Time.unscaledTime * _flickerSpeed, i);
                _unlit[i].color = color;
            }
        }
    }
}
