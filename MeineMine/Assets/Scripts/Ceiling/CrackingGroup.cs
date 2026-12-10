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
    }
}
