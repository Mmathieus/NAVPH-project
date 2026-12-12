using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays a pile of rubble that poured down when it lands</summary>
    public class PourSound : DistantSound
    {
        [SerializeField] private RubbleFallView _rubbleFallView;
        [Tooltip("Rubble left on the miner pours in the dark of a rescue, the miner is on the surface by then")]
        [SerializeField] private Blackout _blackout;
        [SerializeField] private AudioClip _clip;

        // The frame of the last sound
        private int _lastFrame;

        private void OnEnable()
        {
            _rubbleFallView.PourLanded += OnPourLanded;
        }

        private void OnDisable()
        {
            _rubbleFallView.PourLanded -= OnPourLanded;
        }

        private void OnPourLanded(Vector2Int cell)
        {
            // Piles side by side land in the same frame, the same clip over itself would only be louder
            if (_blackout.IsPlaying || Time.frameCount == _lastFrame)
            {
                return;
            }
            _lastFrame = Time.frameCount;
            PlayFrom(_clip, cell);
        }
    }
}
