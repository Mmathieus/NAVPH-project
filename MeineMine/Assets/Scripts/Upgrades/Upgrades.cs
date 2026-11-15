using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the owned tier of each upgrade, tier 1 is owned from the start</summary>
    public class Upgrades : MonoBehaviour
    {
        // Index of the owned tier in UpgradeType.Tiers, an upgrade never bought is missing -> index 0, tier 1
        private readonly Dictionary<UpgradeType, int> _tierIndices = new Dictionary<UpgradeType, int>();

        /// <summary>The upgrade went one tier up</summary>
        public event Action<UpgradeType> UpgradeBought;

        /// <summary>Owned tier counted from 1 as in GDD 5.2</summary>
        public int TierOf(UpgradeType upgrade)
        {
            return _tierIndices.GetValueOrDefault(upgrade) + 1;
        }

        /// <summary>The owned tier is the last one, there is no next tier to buy</summary>
        public bool IsMaxed(UpgradeType upgrade)
        {
            return TierOf(upgrade) == upgrade.Tiers.Count;
        }

        /// <summary>Price of the next tier, the caller checks IsMaxed first</summary>
        public int NextPrice(UpgradeType upgrade)
        {
            // The owned tier counted from 1 is the index of the next one
            return upgrade.Tiers[TierOf(upgrade)].Price;
        }

        /// <summary>The value of the owned tier: seconds per point of hardness, pieces or blocks</summary>
        public float ValueOf(UpgradeType upgrade)
        {
            return upgrade.Tiers[_tierIndices.GetValueOrDefault(upgrade)].Value;
        }

        /// <summary>Raises the upgrade one tier, the shop checks IsMaxed and pays for it first</summary>
        public void Buy(UpgradeType upgrade)
        {
            _tierIndices[upgrade] = _tierIndices.GetValueOrDefault(upgrade) + 1;
            UpgradeBought?.Invoke(upgrade);
        }
    }
}
