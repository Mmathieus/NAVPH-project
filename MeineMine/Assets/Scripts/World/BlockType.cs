using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>One kind of block with its numbers from the block table in GDD chapter 6</summary>
    [CreateAssetMenu(menuName = "Meine Mine/BlockType")]
    public class BlockType : ScriptableObject
    {
        [Tooltip("Short name of a resource on the contract board and in the HUD, as in the palette of GDD chapter 8")]
        [SerializeField] private string _displayName;
        [Tooltip("Points, dig time is hardness times the dig time per point of the pickaxe")]
        [SerializeField] private int _hardness;
        [Tooltip("Blocks, how many steps sideways from a column down to the bottom or a support the block still holds")]
        [SerializeField] private int _stability;
        [Tooltip("Money per piece in a contract reward")]
        [SerializeField] private int _value;
        [Tooltip("Spoil has no value and goes to the spoil heap, not to the warehouse")]
        [SerializeField] private bool _isSpoil;
        [Tooltip("Only the foundation cannot be dug")]
        [SerializeField] private bool _isDiggable = true;
        [Tooltip("The tile of an ore is a transparent overlay, WorldView draws the rock of the cell under it")]
        [SerializeField] private bool _isOre;
        [Tooltip("Rubble never cracks, it pours into an empty cell under it")]
        [SerializeField] private bool _isRubble;
        [Tooltip("How WorldView draws the block")]
        [SerializeField] private TileBase _tile;
        [Tooltip("Only a rock, WorldView draws it in a dug cell of its layer")]
        [SerializeField] private TileBase _backWallTile;
        [Tooltip("Only a rock, a collapse crushes its block or an ore in it into this rubble")]
        [SerializeField] private BlockType _rubble;
        [Tooltip("Sound of a hit of the pickaxe, not on an ore: it sounds like the rock of its layer")]
        [SerializeField] private AudioClip _digClip;

        public string DisplayName => _displayName;
        public int Hardness => _hardness;
        public int Stability => _stability;
        public int Value => _value;
        public bool IsSpoil => _isSpoil;
        public bool IsDiggable => _isDiggable;
        public bool IsOre => _isOre;
        public bool IsRubble => _isRubble;
        public TileBase Tile => _tile;
        public TileBase BackWallTile => _backWallTile;
        public BlockType Rubble => _rubble;
        public AudioClip DigClip => _digClip;
    }
}
