using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Cracking blocks that touch by a side or a corner, they fall together</summary>
    public class CrackingGroup
    {
        private readonly List<Vector2Int> _cells;

        public CrackingGroup(List<Vector2Int> cells, float startTime, float warning)
        {
            _cells = cells;
            FallTime = startTime + warning;
        }

        public IReadOnlyList<Vector2Int> Cells => _cells;
        /// <summary>End of the shortest warning, from then the group can fall and its cracks are at the second stage</summary>
        public float FallTime { get; }
        public bool CanFall => Time.time >= FallTime;

        /// <summary>Block of the group nearest to the cell</summary>
        public Vector2Int NearestTo(Vector2Int cell)
        {
            Vector2Int nearest = _cells[0];
            foreach (Vector2Int candidate in _cells)
            {
                if (Vector2Int.Distance(candidate, cell) < Vector2Int.Distance(nearest, cell))
                {
                    nearest = candidate;
                }
            }
            return nearest;
        }

        /// <summary>Blocks from the cell to the nearest block of the group</summary>
        public float DistanceTo(Vector2Int cell)
        {
            return Vector2Int.Distance(NearestTo(cell), cell);
        }
    }
}
