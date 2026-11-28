using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.Serialization;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Lights the world by whole cells from daylight, the lamp and the torches, an unlit cell shows the darkness block</summary>
    public class LightingView : MonoBehaviour
    {
        // Sky rows of the light texture above the surface, more than the camera ever shows above the miner
        private const int SkyRows = 24;
        // Noise row of the lamp flicker, below the rows of all torches
        private const float LampFlickerRow = -1f;
        private static readonly Vector2Int[] Sides = { Vector2Int.up, Vector2Int.right, Vector2Int.down, Vector2Int.left };

        [SerializeField] private World _world;
        [FormerlySerializedAs("_miner")]
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private Upgrades _upgrades;
        [SerializeField] private UpgradeType _lamp;
        [Tooltip("Lamp tier from which the lamp is electric, white and steady, GDD 5.2")]
        [SerializeField] private int _electricLampTier = 3;
        [SerializeField] private Torches _torches;
        [Tooltip("Blocks from a torch that is not fading to where full light ends, GDD chapter 4")]
        [SerializeField] private float _torchRadius = 4f;
        [Tooltip("Torch and lamp before the electric one, GDD chapter 8")]
        [FormerlySerializedAs("_lampColor")]
        [SerializeField] private Color _warmColor = new Color32(0xFF, 0xD2, 0x7A, 0xFF);
        [Tooltip("Share of the way from white light to the warm color")]
        [FormerlySerializedAs("_lampTint")]
        [SerializeField] private float _warmTint = 0.3f;
        [Tooltip("Share of brightness a torch or a lamp before the electric one loses at the deepest flicker")]
        [SerializeField] private float _flickerDepth = 0.08f;
        [Tooltip("Speed of the flicker, higher flickers faster")]
        [SerializeField] private float _flickerSpeed = 4f;
        [Tooltip("Sprite light at the origin of the grid, every lit sprite is multiplied by its texture")]
        [SerializeField] private Light2D _light;
        [Tooltip("Only darkness, Sprite-Unlit-Default material, its renderer sorts above the miner and under the cursor")]
        [SerializeField] private Tilemap _darkness;
        [SerializeField] private TileBase _darknessTile;
        [Tooltip("Blocks past the radius where the light is dimmed before darkness, GDD chapter 4")]
        [SerializeField] private int _falloffBlocks = 1;
        [Tooltip("Brightness in the falloff, 1 is full light")]
        [SerializeField] private float _falloffBrightness = 0.5f;
        [Tooltip("Brightness by rock blocks the light passed through, the first for none, darkness past the last, GDD chapter 4")]
        [SerializeField] private float[] _brightnessThroughRock = { 1f, 0.55f, 0.3f };
        [Tooltip("Depth in blocks down to which daylight is full, deeper it fades in the steps of light through rock, GDD chapter 4")]
        [SerializeField] private int _fullDaylightDepth = 3;
        [Tooltip("Share of the darkness block over a dim cell for each missing brightness, so the steps join the darkness")]
        [SerializeField] private float _darknessBlend = 0.7f;

        // Indexed [x, y] like World, with the sky rows on top, without flicker
        private float[,] _brightness;
        // Indexed the same, the tint of the strongest light in the cell times its flicker
        private Color[,] _tints;
        // Indexed the same, daylight never changes -> worked out once, a cell the lights left goes back to it
        private float[,] _daylight;
        // Alpha of the darkness block in each cell of the world, only a change is drawn
        private float[,] _drawnDarkness;
        private Texture2D _texture;
        private Color32[] _pixels;
        // Cells the lights raised above daylight this frame and last frame, only these are drawn again
        private List<Vector2Int> _litCells = new List<Vector2Int>();
        private List<Vector2Int> _lastLitCells = new List<Vector2Int>();
        // Rock blocks the light passed through before each cell it reached, for the light being added
        private readonly Dictionary<Vector2Int, int> _rockDepths = new Dictionary<Vector2Int, int>();
        // Cells waiting to be searched, one queue for each count of rock blocks
        private Queue<Vector2Int>[] _layers;

        private void Awake()
        {
            _layers = new Queue<Vector2Int>[_brightnessThroughRock.Length];
            for (int depth = 0; depth < _layers.Length; depth++)
            {
                _layers[depth] = new Queue<Vector2Int>();
            }
        }

        private void OnEnable()
        {
            _world.Filled += OnFilled;
        }

        private void LateUpdate()
        {
            // One tint for the torches and the lamp -> no edge between two tints where their lights meet
            Color warm = Color.Lerp(Color.white, _warmColor, _warmTint);
            // The lamp is on the helmet, in the cell above the feet
            bool isElectric = _upgrades.TierOf(_lamp) >= _electricLampTier;
            AddLight(
                CenterOf(_movement.Cell + Vector2Int.up),
                _upgrades.ValueOf(_lamp),
                isElectric ? 1f : FlickerOf(LampFlickerRow),
                isElectric ? Color.white : warm
            );
            foreach (Vector2Int torch in _world.TorchCells)
            {
                // Noise rows more than 1 apart barely match -> torches side by side flicker on their own
                AddLight(
                    CenterOf(torch),
                    _torchRadius * _torches.RadiusShareOf(torch),
                    FlickerOf(torch.x * 1.7f + torch.y * 2.9f),
                    warm
                );
            }
            Draw();
        }

        private void OnDisable()
        {
            _world.Filled -= OnFilled;
        }

        private void OnFilled()
        {
            _brightness = new float[_world.Width, _world.Height + SkyRows];
            _tints = new Color[_world.Width, _world.Height + SkyRows];
            _daylight = new float[_world.Width, _world.Height + SkyRows];
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height + SkyRows; y++)
                {
                    _daylight[x, y] = DaylightAt(new Vector2Int(x, y));
                    _brightness[x, y] = _daylight[x, y];
                    _tints[x, y] = Color.white;
                }
            }
            _drawnDarkness = new float[_world.Width, _world.Height];
            // Without mipmaps and filtering each pixel stays one sharp cell.
            // An sRGB texture like the sprites -> brightness 0.5 halves their color as in the preview.
            _texture = new Texture2D(_world.Width, _world.Height + SkyRows, TextureFormat.RGBA32, false)
            {
                filterMode = FilterMode.Point,
                wrapMode = TextureWrapMode.Clamp
            };
            _pixels = new Color32[_texture.width * _texture.height];
            // 1 pixel per unit -> 1 pixel per cell, a tight outline would follow the still empty texture -> FullRect
            _light.lightCookieSprite = Sprite.Create(
                _texture,
                new Rect(0, 0, _texture.width, _texture.height),
                Vector2.zero,
                1,
                0,
                SpriteMeshType.FullRect
            );
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height; y++)
                {
                    _darkness.SetTile(new Vector3Int(x, y, 0), _darknessTile);
                    _drawnDarkness[x, y] = 1f;
                }
            }
            // Daylight never changes -> every cell is drawn once here, later only the cells the lights reach
            for (int x = 0; x < _texture.width; x++)
            {
                for (int y = 0; y < _texture.height; y++)
                {
                    DrawCell(x, y);
                }
            }
        }

        // Daylight goes through rock, only the depth counts, the sky is a negative depth
        private float DaylightAt(Vector2Int cell)
        {
            int depth = _world.DepthOf(cell);
            if (depth < _fullDaylightDepth)
            {
                return 1f;
            }
            int step = depth - _fullDaylightDepth + 1;
            return step < _brightnessThroughRock.Length ? _brightnessThroughRock[step] : 0f;
        }

        /// <summary>Raises the brightness of each cell the light reaches by distance and rock blocks on the way</summary>
        private void AddLight(Vector2 center, float radius, float flicker, Color tint)
        {
            // Search in layers by rock blocks on the way: first every cell reached through dug cells only, then behind 1 block.
            // A cell found again behind fewer blocks moves to the lower layer, its entry in the higher one is skipped.
            _rockDepths.Clear();
            // The size of a texture is a call into the engine -> read once, not for every cell
            int width = _texture.width;
            int height = _texture.height;
            var start = Vector2Int.FloorToInt(center);
            _rockDepths[start] = 0;
            _layers[0].Enqueue(start);
            for (int depth = 0; depth < _layers.Length; depth++)
            {
                while (_layers[depth].Count > 0)
                {
                    Vector2Int cell = _layers[depth].Dequeue();
                    if (_rockDepths[cell] < depth)
                    {
                        continue;
                    }
                    float step = Vector2.Distance(CenterOf(cell), center) <= radius ? 1f : _falloffBrightness;
                    float brightness = step * _brightnessThroughRock[depth];
                    // The strongest light gives the cell its brightness and tint, lights do not add up
                    if (brightness > _brightness[cell.x, cell.y])
                    {
                        _brightness[cell.x, cell.y] = brightness;
                        // Only the light texture flickers -> the darkness block changes only when a light moves
                        _tints[cell.x, cell.y] = tint * flicker;
                        _litCells.Add(cell);
                    }
                    // The cell itself does not dim its own light, only the cells behind it
                    int nextDepth = depth + (_world.IsEmpty(cell) ? 0 : 1);
                    if (nextDepth == _layers.Length)
                    {
                        continue;
                    }
                    foreach (Vector2Int side in Sides)
                    {
                        Vector2Int next = cell + side;
                        bool isOnTexture = next.x >= 0 && next.x < width && next.y >= 0 && next.y < height;
                        if (!isOnTexture || Vector2.Distance(CenterOf(next), center) > radius + _falloffBlocks)
                        {
                            continue;
                        }
                        if (!_rockDepths.TryGetValue(next, out int known) || nextDepth < known)
                        {
                            _rockDepths[next] = nextDepth;
                            _layers[nextDepth].Enqueue(next);
                        }
                    }
                }
            }
        }

        /// <summary>Draws the cells the lights reach now or reached last frame, then puts this frame's cells back to daylight</summary>
        private void Draw()
        {
            // Last frame's cells are drawn too -> a cell the light left shows daylight again
            foreach (Vector2Int cell in _lastLitCells)
            {
                DrawCell(cell.x, cell.y);
            }
            foreach (Vector2Int cell in _litCells)
            {
                DrawCell(cell.x, cell.y);
            }
            _texture.SetPixels32(_pixels);
            _texture.Apply();
            // The lights of the next frame start from daylight
            foreach (Vector2Int cell in _litCells)
            {
                _brightness[cell.x, cell.y] = _daylight[cell.x, cell.y];
                _tints[cell.x, cell.y] = Color.white;
            }
            // Swap -> this frame's cells become last frame's, the other list is emptied for the next frame
            (_litCells, _lastLitCells) = (_lastLitCells, _litCells);
            _litCells.Clear();
        }

        /// <summary>Brightness of one cell into the light texture, its darkness block only when its alpha changed</summary>
        private void DrawCell(int x, int y)
        {
            // Color converts to Color32 on its own, each channel rounded to 0 to 255
            Color color = _tints[x, y] * _brightness[x, y];
            _pixels[y * _texture.width + x] = new Color(color.r, color.g, color.b, 1f);
            // The sky rows have no darkness block
            if (y >= _world.Height)
            {
                return;
            }
            float alpha = _brightness[x, y] > 0 ? (1 - _brightness[x, y]) * _darknessBlend : 1f;
            if (alpha != _drawnDarkness[x, y])
            {
                _darkness.SetColor(new Vector3Int(x, y, 0), new Color(1, 1, 1, alpha));
                _drawnDarkness[x, y] = alpha;
            }
        }

        // Only brightness flickers, the radius stays -> the edges of the steps of light stand still
        private float FlickerOf(float noiseRow)
        {
            return 1f - _flickerDepth * Mathf.PerlinNoise(Time.time * _flickerSpeed, noiseRow);
        }

        private static Vector2 CenterOf(Vector2Int cell)
        {
            return cell + new Vector2(0.5f, 0.5f);
        }
    }
}
