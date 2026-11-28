using UnityEngine;

namespace MeineMine
{
    /// <summary>A building on the surface, the miner in front of it uses it with E</summary>
    public class Building : MonoBehaviour
    {
        [Tooltip("Blocks, from GDD chapter 6, the position is the bottom middle of the building")]
        [SerializeField] private int _width;

        /// <summary>Cell of the feet of the miner in front of the middle of the building, on the surface</summary>
        public Vector2Int FrontCell => Vector2Int.FloorToInt(transform.position);

        /// <summary>Whether the cell lies in a column of the building</summary>
        public bool IsInFront(Vector2Int cell)
        {
            // The position is the bottom middle -> the left column lies half the width to the left
            int left = Mathf.RoundToInt(transform.position.x - _width / 2f);
            // The foundation under the building cannot be dug -> the miner in its columns stands on the surface, only the column counts
            return cell.x >= left && cell.x < left + _width;
        }
    }
}
