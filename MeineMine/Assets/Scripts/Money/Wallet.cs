using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the money of the player, completed contracts add to it</summary>
    public class Wallet : MonoBehaviour
    {
        [Tooltip("Money at the start of the game, GDD chapter 5")]
        [SerializeField] private int _startMoney;

        private int _money;

        public int Money => _money;
        public event Action MoneyChanged;

        private void Awake()
        {
            _money = _startMoney;
        }

        /// <summary>Adds the reward of a completed contract</summary>
        public void Add(int amount)
        {
            _money += amount;
            MoneyChanged?.Invoke();
        }
    }
}
