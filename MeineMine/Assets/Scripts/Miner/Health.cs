using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the health of the miner, a fall or a collapse takes points of it</summary>
    public class Health : MonoBehaviour
    {
        [Tooltip("Points, full health from GDD 5.5")]
        [SerializeField] private int _maxPoints = 100;

        private int _points;

        public int Points => _points;
        public int MaxPoints => _maxPoints;
        public event Action HealthChanged;

        private void Awake()
        {
            _points = _maxPoints;
        }

        /// <summary>Takes the points of damage, health never goes below 0</summary>
        public void Damage(int points)
        {
            _points = Mathf.Max(_points - points, 0);
            HealthChanged?.Invoke();
        }
    }
}
