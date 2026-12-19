using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows each tip once a game when its trigger first happens, one after another over the running game</summary>
    public class Tips : MonoBehaviour
    {
        [SerializeField] private Screens _screens;
        [SerializeField] private Dialog _dialog;
        [SerializeField] private Basket _basket;
        [SerializeField] private Carriers _carriers;
        [SerializeField] private Warehouse _warehouse;
        [SerializeField] private ContractBoard _board;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private LightingView _lighting;
        [SerializeField] private Ceiling _ceiling;
        [SerializeField] private Health _health;
        [SerializeField] private MinerPlacing _placing;
        [SerializeField] private SupplyType _ladder;
        [SerializeField] private CrackSound _crackSound;
        [Tooltip("Shown at the start of the game, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _gameStartTip;
        [Tooltip("Shown at the first full basket with no idle carrier, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _fullBasketTip;
        [Tooltip("Shown at the first full basket an idle carrier has no route to, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _noRouteTip;
        [Tooltip("Shown when the warehouse first has enough for a contract, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _completableContractTip;
        [Tooltip("Shown when the miner first goes where daylight does not reach, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _belowDaylightTip;
        [Tooltip("Shown at the first cracking ceiling the miner hears, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _crackTip;
        [Tooltip("Shown at the first damage, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _damageTip;
        [Tooltip("Shown when the first carrier is bought, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _carrierBoughtTip;
        [Tooltip("Shown in the first shaft or at the first placed ladder, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _ladderTip;

        // Each trigger shows its tip once, a trigger happening again adds nothing
        private readonly HashSet<TipTrigger> _triggered = new HashSet<TipTrigger>();
        private readonly Queue<string> _waiting = new Queue<string>();
        private bool _areTipsEnabled = true;

        private void OnEnable()
        {
            _dialog.TipsDisabled += OnTipsDisabled;
            _basket.BasketChanged += OnBasketChanged;
            _carriers.CarriersChanged += OnCarriersChanged;
            _warehouse.BasketUnloaded += OnBasketUnloaded;
            _health.HealthChanged += OnHealthChanged;
            _placing.SupplyPlaced += OnSupplyPlaced;
        }

        private void Start()
        {
            Trigger(TipTrigger.GameStart, _gameStartTip);
        }

        private void Update()
        {
            // Daylight, a shaft and cracks in range come with no event -> checked every frame, Trigger shows each tip once
            if (!_lighting.HasDaylight(_movement.Cell))
            {
                Trigger(TipTrigger.BelowDaylight, _belowDaylightTip);
            }
            if (_movement.IsInShaft)
            {
                Trigger(TipTrigger.Ladder, _ladderTip);
            }
            if (IsCrackInRange())
            {
                Trigger(TipTrigger.Crack, _crackTip);
            }
            // A tip triggered under a screen, a window or a blackout waits for the game.
            // The accident summary opens in the dark of the blackout -> it always comes before the tips.
            if (_waiting.Count > 0 && !_screens.IsOpen)
            {
                _dialog.ShowTip(_waiting.Dequeue());
            }
        }

        private void OnDisable()
        {
            _dialog.TipsDisabled -= OnTipsDisabled;
            _basket.BasketChanged -= OnBasketChanged;
            _carriers.CarriersChanged -= OnCarriersChanged;
            _warehouse.BasketUnloaded -= OnBasketUnloaded;
            _health.HealthChanged -= OnHealthChanged;
            _placing.SupplyPlaced -= OnSupplyPlaced;
        }

        private void Trigger(TipTrigger trigger, string tip)
        {
            if (_areTipsEnabled && _triggered.Add(trigger))
            {
                _waiting.Enqueue(tip);
            }
        }

        // Until the end of the game, the tips are not remembered between games
        private void OnTipsDisabled()
        {
            _areTipsEnabled = false;
            _waiting.Clear();
        }

        private void OnBasketChanged()
        {
            CheckFullBasket();
        }

        // The game starts with no carrier (GDD 5.4) -> the first one is bought.
        // A carrier back at the warehouse can find the basket full with no route to it.
        private void OnCarriersChanged()
        {
            if (_carriers.All.Count > 0)
            {
                Trigger(TipTrigger.CarrierBought, _carrierBoughtTip);
            }
            CheckFullBasket();
        }

        // Only unloading adds to the warehouse -> before the first contract is handed in, only it makes one completable
        private void OnBasketUnloaded()
        {
            foreach (Contract offer in _board.Offers)
            {
                if (_board.CanComplete(offer))
                {
                    Trigger(TipTrigger.CompletableContract, _completableContractTip);
                    return;
                }
            }
        }

        // Health is full at the start -> the first change that leaves it short is the first damage
        private void OnHealthChanged()
        {
            if (!_health.IsFull)
            {
                Trigger(TipTrigger.Damage, _damageTip);
            }
        }

        // A ladder placed before the first shaft -> the player knows its key but not yet how to climb
        private void OnSupplyPlaced(Vector2Int cell, SupplyType supply)
        {
            if (supply == _ladder)
            {
                Trigger(TipTrigger.Ladder, _ladderTip);
            }
        }

        // An idle carrier with a route swaps the full basket in this frame -> a tip would advise for nothing
        private void CheckFullBasket()
        {
            if (!_basket.IsFull)
            {
                return;
            }
            if (!_carriers.HasIdle)
            {
                Trigger(TipTrigger.FullBasket, _fullBasketTip);
            }
            else if (!_carriers.HasRoute)
            {
                Trigger(TipTrigger.NoRoute, _noRouteTip);
            }
        }

        // Cracks farther away the player neither hears nor sees
        private bool IsCrackInRange()
        {
            foreach (CrackingGroup group in _ceiling.CrackingGroups)
            {
                if (group.DistanceTo(_movement.Cell) <= _crackSound.Range)
                {
                    return true;
                }
            }
            return false;
        }
    }
}
