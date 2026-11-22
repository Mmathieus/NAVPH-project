using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Draws cracks over each cracking block of Ceiling, grown once its group can fall</summary>
    public class CrackView : MonoBehaviour
    {
        [SerializeField] private Ceiling _ceiling;
        [Tooltip("Only cracks, its renderer sorts above Edges, as high as Ladders: a cracking block never has a ladder")]
        [SerializeField] private Tilemap _cracks;
        [Tooltip("Crack_0 to Crack_2")]
        [SerializeField] private TileBase _firstStage;
        [Tooltip("Crack_3 to Crack_5, the variants in the same order -> each cell grows its own crack")]
        [SerializeField] private TileBase _secondStage;

        // Cells with a crack drawn, cleared before each redraw
        private readonly List<Vector2Int> _drawn = new List<Vector2Int>();

        private void OnEnable()
        {
            _ceiling.CracksChanged += OnCracksChanged;
        }

        private void OnDisable()
        {
            _ceiling.CracksChanged -= OnCracksChanged;
        }

        private void OnCracksChanged()
        {
            foreach (Vector2Int cell in _drawn)
            {
                _cracks.SetTile((Vector3Int)cell, null);
            }
            _drawn.Clear();
            foreach (CrackingGroup group in _ceiling.CrackingGroups)
            {
                TileBase tile = group.CanFall ? _secondStage : _firstStage;
                foreach (Vector2Int cell in group.Cells)
                {
                    _cracks.SetTile((Vector3Int)cell, tile);
                    _drawn.Add(cell);
                }
            }
        }
    }
}
