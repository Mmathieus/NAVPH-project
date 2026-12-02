using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Carriers and their trips, an idle carrier takes the basket of the miner to the warehouse, full or on key C</summary>
    public class Carriers : MonoBehaviour
    {
        /// <summary>One HUD slot each, the price is tuned instead (game.md §5)</summary>
        public const int Limit = 4;

        [SerializeField] private World _world;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private Basket _basket;
        [SerializeField] private Warehouse _warehouse;
        [Tooltip("The warehouse, a route starts in front of its middle")]
        [SerializeField] private Building _warehouseBuilding;
        [Tooltip("Carriers at the start of the game, GDD chapter 5")]
        [SerializeField] private int _startCount;
        [Tooltip("Price of the first carrier, GDD chapter 5")]
        [SerializeField] private int _firstPrice = 20;
        [Tooltip("Each next carrier costs this many times the one before, GDD chapter 5")]
        [SerializeField] private float _priceGrowth = 2f;
        [Tooltip("Seconds per block walked sideways, as the miner, GDD 5.2")]
        [SerializeField] private float _tripTimePerBlock = 0.2f;
        [Tooltip("Seconds per step of stairs up or down, as the miner on average, GDD 5.2")]
        [SerializeField] private float _stairsTimePerBlock = 0.3f;
        [Tooltip("Seconds per block of a ladder, as the miner, GDD 5.2")]
        [SerializeField] private float _climbTimePerBlock = 0.4f;

        private readonly List<Carrier> _carriers = new List<Carrier>();
        private RouteFinder _routeFinder;
        // A changed cell can change any route -> the routes are found again once, when a route is needed next
        private bool _areRoutesStale = true;
        // Where the miner last stood
        private Vector2Int _minerCell;

        /// <summary>In the order they were bought, the HUD gives each his own slot</summary>
        public IReadOnlyList<Carrier> All => _carriers;
        public bool HasIdle => TryGetIdle(out _);
        /// <summary>An idle carrier can come to the miner and back</summary>
        public bool HasRoute => TryGetRouteTime(out _);
        public bool IsAtLimit => _carriers.Count >= Limit;
        /// <summary>Price of the next carrier, it grows with the carriers bought</summary>
        public int NextPrice => Mathf.RoundToInt(_firstPrice * Mathf.Pow(_priceGrowth, _carriers.Count));

        /// <summary>A carrier was bought, left, reached the warehouse or came back</summary>
        public event Action CarriersChanged;
        public event Action BasketSwapped;
        /// <summary>Key C was rejected without an idle carrier or a route, the HUD shows it on the carrier slots</summary>
        public event Action CarriersRejected;

        private void Awake()
        {
            _routeFinder = new RouteFinder(_world, _tripTimePerBlock, _stairsTimePerBlock, _climbTimePerBlock);
            for (int i = 0; i < _startCount; i++)
            {
                _carriers.Add(new Carrier());
            }
        }

        private void OnEnable()
        {
            _world.CellChanged += OnCellChanged;
        }

        // After Update, where the miner digs -> a basket filled in this frame is swapped before the HUD draws it full.
        // Every frame, so a full basket waiting for a carrier or a route goes as soon as both are there.
        private void LateUpdate()
        {
            // Falling or stepping up the feet are between rows, in a cell with no floor -> the cell from before counts
            if (!_movement.IsFalling && !_movement.IsSteppingUp)
            {
                _minerCell = _movement.Cell;
            }
            bool hasChanged = false;
            foreach (Carrier carrier in _carriers)
            {
                // Unloading first, HasReturned waits for it
                if (carrier.HasArrived)
                {
                    _warehouse.Unload(carrier.Unload());
                    hasChanged = true;
                }
                if (carrier.HasReturned)
                {
                    carrier.Return();
                    hasChanged = true;
                }
            }
            if (hasChanged)
            {
                CarriersChanged?.Invoke();
            }
            if (_basket.IsFull && TryGetIdle(out Carrier idle) && TryGetRouteTime(out float routeTime))
            {
                Swap(idle, routeTime);
            }
        }

        private void OnDisable()
        {
            _world.CellChanged -= OnCellChanged;
        }

        /// <summary>Sends the basket with an idle carrier, full or not, rejected when it is empty or no carrier can come</summary>
        public void Haul()
        {
            // Before the first carrier is bought key C does nothing -> the basket bar would show a wrong cause
            if (_carriers.Count == 0)
            {
                return;
            }
            // An empty basket comes first, not even a carrier back would have anything to take
            if (_basket.IsEmpty)
            {
                _basket.Reject();
                return;
            }
            if (!TryGetIdle(out Carrier idle) || !TryGetRouteTime(out float routeTime))
            {
                CarriersRejected?.Invoke();
                return;
            }
            Swap(idle, routeTime);
        }

        /// <summary>Pieces of the block type in the baskets of all carriers on the way to the warehouse</summary>
        public int CountOf(BlockType block)
        {
            int count = 0;
            foreach (Carrier carrier in _carriers)
            {
                count += carrier.CountOf(block);
            }
            return count;
        }

        /// <summary>Adds one idle carrier, the shop pays for him and checks IsAtLimit first</summary>
        public void Buy()
        {
            _carriers.Add(new Carrier());
            CarriersChanged?.Invoke();
        }

        // The first idle carrier in the list, false when all are away
        private bool TryGetIdle(out Carrier idle)
        {
            foreach (Carrier carrier in _carriers)
            {
                if (carrier.IsIdle)
                {
                    idle = carrier;
                    return true;
                }
            }
            idle = null;
            return false;
        }

        // Seconds one way from the warehouse to the miner, false without a route there and back
        private bool TryGetRouteTime(out float time)
        {
            if (_areRoutesStale)
            {
                _routeFinder.Find(_warehouseBuilding.FrontCell);
                _areRoutesStale = false;
            }
            return _routeFinder.TryGetTime(_minerCell, out time);
        }

        // The carrier takes the basket of the miner, his trip keeps the route time of now
        private void Swap(Carrier carrier, float routeTime)
        {
            carrier.Leave(_basket.TakeAll(), routeTime);
            BasketSwapped?.Invoke();
            CarriersChanged?.Invoke();
        }

        private void OnCellChanged(Vector2Int cell)
        {
            _areRoutesStale = true;
        }
    }
}
