using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Flickers the torch light in the adit of the menu by brightness only, as LightingView flickers torches in the game</summary>
    public class TorchFlicker : MonoBehaviour
    {
        [Tooltip("LeftUnlit and RightUnlit, the adit without the light of one torch over the lit Picture")]
        [SerializeField] private Image[] _unlit;

        // Unscaled time -> the torches flicker on under the end screen too, the background is not the game
        private void Update()
        {
            for (int i = 0; i < _unlit.Length; i++)
            {
                // The unlit adit shows through by the share of brightness lost, each torch has its own row of the noise
                Color color = _unlit[i].color;
                color.a = Flicker.LossAt(Time.unscaledTime, i);
                _unlit[i].color = color;
            }
        }
    }
}
