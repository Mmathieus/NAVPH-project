using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the order of all contracts and the ones offered on the board, completes them for their reward</summary>
    public class ContractBoard : MonoBehaviour
    {
        // GDD chapter 5, the board offers three contracts
        private const int OfferCount = 3;

        [Tooltip("All contracts in the order of GDD chapter 5, by the depth of their resources")]
        [SerializeField] private Contract[] _contracts;
        [SerializeField] private Warehouse _warehouse;
        [SerializeField] private Wallet _wallet;

        private readonly List<Contract> _offers = new List<Contract>();
        // Index in _contracts of the next contract to offer
        private int _nextIndex;
        private int _completedCount;

        /// <summary>Offered contracts in the order of all contracts</summary>
        public IReadOnlyList<Contract> Offers => _offers;
        public int CompletedCount => _completedCount;
        public int ContractCount => _contracts.Length;
        public event Action ContractCompleted;

        private void Awake()
        {
            FillOffers();
        }

        /// <summary>Whether the warehouse holds the pieces of every item</summary>
        public bool CanComplete(Contract contract)
        {
            foreach (ContractItem item in contract.Items)
            {
                if (_warehouse.CountOf(item.Resource) < item.Count)
                {
                    return false;
                }
            }
            return true;
        }

        /// <summary>Pieces of a resource the contracts not completed yet want together</summary>
        public int NeededCountOf(BlockType resource)
        {
            int count = 0;
            // The offered ones and the ones still to come, every other contract is completed
            foreach (Contract contract in _offers)
            {
                count += contract.CountOf(resource);
            }
            for (int i = _nextIndex; i < _contracts.Length; i++)
            {
                count += _contracts[i].CountOf(resource);
            }
            return count;
        }

        /// <summary>Takes the pieces from the warehouse and pays the reward, the caller checks CanComplete first</summary>
        public void Complete(Contract contract)
        {
            foreach (ContractItem item in contract.Items)
            {
                _warehouse.Take(item.Resource, item.Count);
            }
            _wallet.Add(contract.Reward);
            _offers.Remove(contract);
            _completedCount++;
            FillOffers();
            ContractCompleted?.Invoke();
        }

        // The next contract always comes later in the order than all offered ones -> adding it at the end keeps the offers in order
        private void FillOffers()
        {
            while (_offers.Count < OfferCount && _nextIndex < _contracts.Length)
            {
                _offers.Add(_contracts[_nextIndex]);
                _nextIndex++;
            }
        }
    }
}
