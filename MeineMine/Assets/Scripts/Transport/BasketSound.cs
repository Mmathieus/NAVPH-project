using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays a sound when a carrier takes the basket of the miner or the miner unloads it, carriers unload silently</summary>
    public class BasketSound : Sound
    {
        [SerializeField] private Carriers _carriers;
        [SerializeField] private Warehouse _warehouse;
        [Tooltip("A carrier took the basket")]
        [SerializeField] private AudioClip _swapClip;
        [Tooltip("The miner unloaded the basket in front of the warehouse")]
        [SerializeField] private AudioClip _unloadClip;

        private void OnEnable()
        {
            _carriers.BasketSwapped += OnBasketSwapped;
            _warehouse.MinerUnloaded += OnMinerUnloaded;
        }

        private void OnDisable()
        {
            _carriers.BasketSwapped -= OnBasketSwapped;
            _warehouse.MinerUnloaded -= OnMinerUnloaded;
        }

        private void OnBasketSwapped()
        {
            Play(_swapClip);
        }

        private void OnMinerUnloaded()
        {
            Play(_unloadClip);
        }
    }
}
