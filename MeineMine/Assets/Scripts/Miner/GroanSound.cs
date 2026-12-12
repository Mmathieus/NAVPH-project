using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays the groan of the miner hurt by a fall or a collapse</summary>
    public class GroanSound : Sound
    {
        [SerializeField] private Health _health;
        [SerializeField] private AudioClip _clip;

        private void OnEnable()
        {
            _health.Damaged += OnDamaged;
        }

        private void OnDisable()
        {
            _health.Damaged -= OnDamaged;
        }

        private void OnDamaged(int points)
        {
            Play(_clip);
        }
    }
}
