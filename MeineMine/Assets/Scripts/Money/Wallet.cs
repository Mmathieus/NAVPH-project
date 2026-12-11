using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the money of the player, completed contracts add to it, the shop and the rescue take from it</summary>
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

        public bool CanPay(int amount)
        {
            return _money >= amount;
        }

        /// <summary>Takes a purchase or a rescue, the caller checks CanPay first</summary>
        public void Pay(int amount)
        {
            _money -= amount;
            MoneyChanged?.Invoke();
        }
    }
}
