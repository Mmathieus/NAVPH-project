using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Carriers and their trips, an idle carrier swaps the full basket of the miner and takes it to the warehouse</summary>
    public class Carriers : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private Basket _basket;
        [SerializeField] private Warehouse _warehouse;
        [Tooltip("The warehouse, a route starts in front of its middle")]
        [SerializeField] private Building _warehouseBuilding;
        [Tooltip("Carriers at the start of the game, GDD chapter 5")]
        [SerializeField] private int _startCount;
        [Tooltip("Seconds per step sideways or onto a step, GDD 5.2")]
        [SerializeField] private float _tripTimePerBlock = 0.8f;
        [Tooltip("Seconds per block of a ladder, GDD 5.2")]
        [SerializeField] private float _climbTimePerBlock = 1.6f;
        [Tooltip("Seconds a carrier stops in the warehouse, GDD 5.2")]
        [SerializeField] private float _stopTime = 5f;

        private readonly List<Carrier> _carriers = new List<Carrier>();
        private RouteFinder _routeFinder;
        // A changed cell can change any route -> the routes are found again once, when a route is needed next
        private bool _areRoutesStale = true;
        // Where the miner last stood
        private Vector2Int _minerCell;

        /// <summary>A carrier left, reached the warehouse or came back</summary>
        public event Action CarriersChanged;
        public event Action BasketSwapped;

        private void Awake()
        {
            _routeFinder = new RouteFinder(_world, _tripTimePerBlock, _climbTimePerBlock);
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
            if (_basket.IsFull && TryGetIdle(out Carrier idle) && TryGetRouteTime(out float routeTime))
            {
                idle.Leave(_basket.TakeAll(), routeTime, _stopTime);
                hasChanged = true;
                BasketSwapped?.Invoke();
            }
            if (hasChanged)
            {
                CarriersChanged?.Invoke();
            }
        }

        private void OnDisable()
        {
            _world.CellChanged -= OnCellChanged;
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

        private void OnCellChanged(Vector2Int cell)
        {
            _areRoutesStale = true;
        }
    }
}
