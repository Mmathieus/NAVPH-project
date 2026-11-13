using UnityEngine;

namespace MeineMine
{
    /// <summary>One kind of supply the miner carries in the inventory, apart from the basket</summary>
    [CreateAssetMenu(menuName = "Meine Mine/SupplyType")]
    public class SupplyType : ScriptableObject
    {
        [Tooltip("Pieces in the inventory at the start of the game, GDD chapter 5")]
        [SerializeField] private int _startCount;

        public int StartCount => _startCount;
    }
}
