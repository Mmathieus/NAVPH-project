using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>One contract from the contract table in GDD chapter 5, its reward follows from its items</summary>
    [CreateAssetMenu(menuName = "Meine Mine/Contract")]
    public class Contract : ScriptableObject
    {
        [Tooltip("1 to 3 items, the first one is the main item and names the contract")]
        [SerializeField] private ContractItem[] _items;

        public IReadOnlyList<ContractItem> Items => _items;

        /// <summary>Pieces times the value of their resource, summed over all items</summary>
        public int Reward
        {
            get
            {
                int reward = 0;
                foreach (ContractItem item in _items)
                {
                    reward += item.Count * item.Resource.Value;
                }
                return reward;
            }
        }
    }
}
