using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the health of the miner on a bar in points, after healing the bar fills smoothly</summary>
    public class HealthBar : MonoBehaviour
    {
        [SerializeField] private Health _health;
        [Tooltip("The bar turns red at the health a collapse takes")]
        [SerializeField] private Ceiling _ceiling;
        [SerializeField] private Bar _bar;
        [Tooltip("Points per second the bar fills after healing")]
        [SerializeField] private float _fillSpeed = 100f;

        // Points the bar shows, after healing they catch up with the health
        private float _shownPoints;

        private void OnEnable()
        {
            _health.HealthChanged += OnHealthChanged;
        }

        // Health announces only a change -> the bar draws the full health at the start itself
        private void Start()
        {
            _shownPoints = _health.Points;
            Draw();
        }

        // Unscaled time -> the bar fills also under the shop, where the game stands
        private void Update()
        {
            if (_shownPoints >= _health.Points)
            {
                return;
            }
            _shownPoints = Mathf.MoveTowards(_shownPoints, _health.Points, _fillSpeed * Time.unscaledDeltaTime);
            Draw();
        }

        private void OnDisable()
        {
            _health.HealthChanged -= OnHealthChanged;
        }

        // Damage shows at once, healing is left to Update
        private void OnHealthChanged()
        {
            if (_health.Points < _shownPoints)
            {
                _shownPoints = _health.Points;
                Draw();
            }
        }

        private void Draw()
        {
            int points = Mathf.FloorToInt(_shownPoints);
            // Red when the next collapse is an accident
            _bar.Show((float)points / _health.MaxPoints, points.ToString(), points <= _ceiling.CollapseDamage);
        }
    }
}
