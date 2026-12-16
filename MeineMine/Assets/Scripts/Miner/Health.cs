using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the health of the miner, a fall or a collapse takes points of it, a first aid kit heals it</summary>
    public class Health : MonoBehaviour
    {
        [SerializeField] private Inventory _inventory;
        [SerializeField] private SupplyType _firstAidKit;
        [Tooltip("Points, full health from GDD 5.5")]
        [SerializeField] private int _maxPoints = 100;
        [Tooltip("Points of health one first aid kit heals, GDD 5.5")]
        [SerializeField] private int _firstAidKitHeal = 50;

        private int _points;

        public int Points => _points;
        public int MaxPoints => _maxPoints;
        public bool IsFull => _points >= _maxPoints;
        public event Action HealthChanged;
        /// <summary>Points of the damage, also those over the health left</summary>
        public event Action<int> Damaged;
        public event Action AccidentHappened;

        private void Awake()
        {
            _points = _maxPoints;
        }

        /// <summary>Takes the points of damage, health never goes below 0, at 0 an accident happens</summary>
        public void Damage(int points)
        {
            // The accident has happened already -> another injury before the rescue would start a second one
            if (_points == 0)
            {
                return;
            }
            _points = Mathf.Max(_points - points, 0);
            HealthChanged?.Invoke();
            Damaged?.Invoke(points);
            if (_points == 0)
            {
                AccidentHappened?.Invoke();
            }
        }

        /// <summary>Adds the points, health never goes above full</summary>
        public void Heal(int points)
        {
            _points = Mathf.Min(_points + points, _maxPoints);
            HealthChanged?.Invoke();
        }

        /// <summary>Heals with one kit from the inventory, rejected without a kit or at full health</summary>
        public void UseFirstAidKit()
        {
            // Full health is rejected on the slot of the kit like a missing kit -> a red health bar means only low health
            if (!_inventory.Has(_firstAidKit) || IsFull)
            {
                _inventory.Reject(_firstAidKit);
                return;
            }
            _inventory.Take(_firstAidKit);
            Heal(_firstAidKitHeal);
        }
    }
}
