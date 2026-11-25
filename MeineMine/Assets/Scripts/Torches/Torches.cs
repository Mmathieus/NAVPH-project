using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Burns every placed torch down, its light radius shrinks in the last seconds and then it burns out</summary>
    public class Torches : MonoBehaviour
    {
        [SerializeField] private World _world;
        [SerializeField] private MinerPlacing _placing;
        [SerializeField] private SupplyType _torch;
        [Tooltip("Seconds a torch burns from placing until it burns out, GDD chapter 4")]
        [SerializeField] private float _burnTime = 300f;
        [Tooltip("Last seconds of burning in which the light radius shrinks to 0, GDD chapter 4")]
        [SerializeField] private float _fadeTime = 60f;

        // Time.time when each torch in the world burns out, it stops with the time behind an open screen
        private readonly Dictionary<Vector2Int, float> _burnOutTimes = new Dictionary<Vector2Int, float>();
        // Torches that burn out in this frame, removing one changes the dictionary -> they are picked before any is removed
        private readonly List<Vector2Int> _burningOut = new List<Vector2Int>();

        private void OnEnable()
        {
            _placing.SupplyPlaced += OnSupplyPlaced;
            _world.CellChanged += OnCellChanged;
        }

        private void Update()
        {
            _burningOut.Clear();
            foreach (KeyValuePair<Vector2Int, float> torch in _burnOutTimes)
            {
                if (Time.time >= torch.Value)
                {
                    _burningOut.Add(torch.Key);
                }
            }
            // The removed torch comes back through CellChanged -> it is forgotten there, like a torch under rubble
            foreach (Vector2Int cell in _burningOut)
            {
                _world.RemoveTorch(cell);
            }
        }

        private void OnDisable()
        {
            _placing.SupplyPlaced -= OnSupplyPlaced;
            _world.CellChanged -= OnCellChanged;
        }

        /// <summary>Share of the full light radius, 1 until the fade, then evenly down to 0 when the torch burns out</summary>
        public float RadiusShareOf(Vector2Int torch)
        {
            return Mathf.Clamp01((_burnOutTimes[torch] - Time.time) / _fadeTime);
        }

        // A new torch replaces the one in the cell -> it burns from the start, a fading one too
        private void OnSupplyPlaced(Vector2Int cell, SupplyType supply)
        {
            if (supply == _torch)
            {
                _burnOutTimes[cell] = Time.time + _burnTime;
            }
        }

        // Rubble removes the torch in World.PlaceBlock, a burnt out torch is removed in Update
        private void OnCellChanged(Vector2Int cell)
        {
            if (!_world.HasTorch(cell))
            {
                _burnOutTimes.Remove(cell);
            }
        }
    }
}
