using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Rubble of one column that fell in a collapse or a pour, World holds it where it landed already</summary>
    public class RubbleFall
    {
        public RubbleFall(
            Vector2Int landing,
            int height,
            int distance,
            int highestStart,
            bool isPour,
            IReadOnlyList<Vector2Int> brokenLadders,
            IReadOnlyList<Vector2Int> brokenTorches
        )
        {
            Landing = landing;
            Height = height;
            Distance = distance;
            HighestStart = highestStart;
            IsPour = isPour;
            BrokenLadders = brokenLadders;
            BrokenTorches = brokenTorches;
        }

        /// <summary>The lowest cell it landed in</summary>
        public Vector2Int Landing { get; }
        /// <summary>Cells it landed in, from Landing up</summary>
        public int Height { get; }
        /// <summary>Blocks its lowest piece fell</summary>
        public int Distance { get; }
        /// <summary>Rows from Landing up to the highest one rubble lay in before the fall, no piece shows above it</summary>
        public int HighestStart { get; }
        /// <summary>Loose rubble poured down, false for a collapse</summary>
        public bool IsPour { get; }
        /// <summary>Cells it landed in that had a ladder, World broke them already</summary>
        public IReadOnlyList<Vector2Int> BrokenLadders { get; }
        /// <summary>Cells it landed in that had a torch, World broke them already</summary>
        public IReadOnlyList<Vector2Int> BrokenTorches { get; }
    }
}
