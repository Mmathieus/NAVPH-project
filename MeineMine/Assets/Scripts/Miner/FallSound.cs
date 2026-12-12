using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays the landing after a long fall, a drop of 1 block is silent: a step down or digging under the feet</summary>
    public class FallSound : Sound
    {
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private AudioClip _clip;

        private void OnEnable()
        {
            _movement.Landed += OnLanded;
        }

        private void OnDisable()
        {
            _movement.Landed -= OnLanded;
        }

        private void OnLanded(int height)
        {
            if (height >= MinerAnimation.LongFallHeight)
            {
                Play(_clip);
            }
        }
    }
}
