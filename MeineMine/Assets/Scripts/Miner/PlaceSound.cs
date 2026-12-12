using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays the clip of the placed supply</summary>
    public class PlaceSound : Sound
    {
        [SerializeField] private MinerPlacing _placing;

        private void OnEnable()
        {
            _placing.SupplyPlaced += OnSupplyPlaced;
        }

        private void OnDisable()
        {
            _placing.SupplyPlaced -= OnSupplyPlaced;
        }

        private void OnSupplyPlaced(Vector2Int cell, SupplyType supply)
        {
            Play(supply.PlaceClip);
        }
    }
}
