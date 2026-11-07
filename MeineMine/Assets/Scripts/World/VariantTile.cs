using System;
using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Tile that draws one of its sprite variants, chosen by the position of the cell</summary>
    [CreateAssetMenu(menuName = "Meine Mine/VariantTile")]
    public class VariantTile : TileBase
    {
        [SerializeField] private Sprite[] _variants;

        public override void GetTileData(Vector3Int position, ITilemap tilemap, ref TileData tileData)
        {
            // The editor draws a preview of a new tile before it has any variants
            if (_variants == null || _variants.Length == 0)
            {
                return;
            }
            // The same cell always gets the same variant, Abs because % of a negative hash is negative
            tileData.sprite = _variants[Mathf.Abs(HashCode.Combine(position.x, position.y) % _variants.Length)];
            // TileData does not start with defaults, without these the tile would be invisible
            tileData.color = Color.white;
            tileData.transform = Matrix4x4.identity;
        }
    }
}
