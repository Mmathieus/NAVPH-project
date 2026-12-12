using UnityEngine;

namespace MeineMine
{
    /// <summary>One kind of supply the miner carries in the inventory, apart from the basket</summary>
    [CreateAssetMenu(menuName = "Meine Mine/SupplyType")]
    public class SupplyType : ScriptableObject
    {
        [Tooltip("Money for one piece in the shop, GDD chapters 3 to 5")]
        [SerializeField] private int _price;
        [Tooltip("Pieces, the inventory holds no more and the shop sells no more, GDD chapters 3 to 5")]
        [SerializeField] private int _limit;
        [Tooltip("Pieces in the inventory at the start of the game, GDD chapter 5")]
        [SerializeField] private int _startCount;
        [Tooltip("Sound of placing, empty for the first aid kit: it is used, not placed")]
        [SerializeField] private AudioClip _placeClip;

        public int Price => _price;
        public int Limit => _limit;
        public int StartCount => _startCount;
        public AudioClip PlaceClip => _placeClip;
    }
}
