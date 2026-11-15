using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>One upgrade from GDD 5.2 with its tiers, bought one tier after another</summary>
    [CreateAssetMenu(menuName = "Meine Mine/UpgradeType")]
    public class UpgradeType : ScriptableObject
    {
        [Tooltip("Tier 1 first, as in the table of the upgrade in GDD 5.2")]
        [SerializeField] private UpgradeTier[] _tiers;

        public IReadOnlyList<UpgradeTier> Tiers => _tiers;
    }
}
