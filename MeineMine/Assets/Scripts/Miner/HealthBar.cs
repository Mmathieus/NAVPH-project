using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the health of the miner on a bar in points</summary>
    public class HealthBar : MonoBehaviour
    {
        [SerializeField] private Health _health;
        [SerializeField] private Bar _bar;

        private void OnEnable()
        {
            _health.HealthChanged += OnHealthChanged;
        }

        // Health announces only a change -> the bar draws the full health at the start itself
        private void Start()
        {
            OnHealthChanged();
        }

        private void OnDisable()
        {
            _health.HealthChanged -= OnHealthChanged;
        }

        private void OnHealthChanged()
        {
            _bar.Show((float)_health.Points / _health.MaxPoints, _health.Points.ToString(), isWarning: false);
        }
    }
}
