using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>One tier of an upgrade from GDD 5.2, its price and the value it sets</summary>
    [Serializable]
    public struct UpgradeTier
    {
        [Tooltip("Money, tier 1 is owned from the start and its price is not used")]
        [SerializeField] private int _price;
        [Tooltip("Seconds per point of hardness, pieces in the basket or blocks of light radius, GDD 5.2")]
        [SerializeField] private float _value;

        public int Price => _price;
        public float Value => _value;
    }
}
