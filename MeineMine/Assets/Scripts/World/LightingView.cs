using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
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

        [SerializeField] private World _world;
        [Tooltip("Light goes through a cell its rubble still falls into, a torch the rubble broke shines until rubble reaches it")]
        [SerializeField] private RubbleFallView _rubbleFalls;
        [Tooltip("The margin it shows past the world edge is lit and dark like the world")]
        [SerializeField] private CameraFollow _camera;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private Upgrades _upgrades;
        [SerializeField] private UpgradeType _lamp;
        [Tooltip("Lamp tier from which the lamp is electric, white and steady, GDD 5.2")]
        [SerializeField] private int _electricLampTier = 3;
        [SerializeField] private Torches _torches;
        [Tooltip("Blocks from a torch that is not fading to where full light ends, GDD chapter 4")]
        [SerializeField] private float _torchRadius = 4f;
        [Tooltip("Torch and lamp before the electric one, GDD chapter 8")]
        [SerializeField] private Color _warmColor = new Color32(0xFF, 0xD2, 0x7A, 0xFF);
        [Tooltip("Share of the way from white light to the warm color")]
        [SerializeField] private float _warmTint = 0.3f;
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
        [Tooltip("Top rows of the world in full daylight, deeper it fades in the steps of light through rock, GDD chapter 4")]
        [SerializeField] private int _fullDaylightDepth = 3;
        [Tooltip("Share of the darkness block over a dim cell for each missing brightness, so the steps join the darkness")]
        [SerializeField] private float _darknessBlend = 0.7f;

        // Pixel of the light texture in the cell (0, 0), the margin lies left of it and under it
        private Vector2Int _origin;
        // Indexed by the pixel of the cell (cell + _origin), with the margin and the sky rows on top, without flicker
        private float[,] _brightness;
        // Indexed the same, the tint of the strongest light in the cell times its flicker
        private Color[,] _tints;
        // Indexed the same, daylight never changes -> worked out once, a cell the lights left goes back to it
        private float[,] _daylight;
        // Indexed the same without the sky rows, alpha of the darkness block in each cell under the surface, only a change is drawn
        private float[,] _drawnDarkness;
        private Texture2D _texture;
        // Size of the light texture in pixels, read for every cell -> kept here, the size of a texture is a call into the engine
        private int _textureWidth;
        private int _textureHeight;
        private Color32[] _pixels;
        // Cells the lights raised above daylight this frame and last frame, only these are drawn again
        private List<Vector2Int> _litCells = new List<Vector2Int>();
        private List<Vector2Int> _lastLitCells = new List<Vector2Int>();
        // Rock blocks the light passed through before each cell it reached, for the light being added
        private readonly Dictionary<Vector2Int, int> _rockCounts = new Dictionary<Vector2Int, int>();
        // Cells waiting to be searched, one queue for each count of rock blocks
        private Queue<Vector2Int>[] _queues;

        private void Awake()
        {
            _queues = new Queue<Vector2Int>[_brightnessThroughRock.Length];
            for (int rocks = 0; rocks < _queues.Length; rocks++)
            {
                _queues[rocks] = new Queue<Vector2Int>();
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
                AddTorchLight(torch, warm);
            }
            // World has no torch the rubble broke
            foreach (Vector2Int torch in _rubbleFalls.BrokenTorches)
            {
                AddTorchLight(torch, warm);
            }
            Draw();
        }

        private void OnDisable()
        {
            _world.Filled -= OnFilled;
        }

        public bool HasDaylight(Vector2Int cell)
        {
            return DaylightAt(cell) > 0f;
        }

        private void OnFilled()
        {
            _origin = new Vector2Int(_camera.SideMargin, _camera.BottomMargin);
            _textureWidth = _world.Width + 2 * _origin.x;
            _textureHeight = _origin.y + _world.Height + SkyRows;
            _brightness = new float[_textureWidth, _textureHeight];
            _tints = new Color[_textureWidth, _textureHeight];
            _daylight = new float[_textureWidth, _textureHeight];
            for (int x = 0; x < _textureWidth; x++)
            {
                for (int y = 0; y < _textureHeight; y++)
                {
                    _daylight[x, y] = DaylightAt(new Vector2Int(x, y) - _origin);
                    _brightness[x, y] = _daylight[x, y];
                    _tints[x, y] = Color.white;
                }
            }
            _drawnDarkness = new float[_textureWidth, _origin.y + _world.Height];
            // Without mipmaps and filtering each pixel stays one sharp cell.
            // An sRGB texture like the sprites -> brightness 0.5 halves their color as in the preview.
            _texture = new Texture2D(_textureWidth, _textureHeight, TextureFormat.RGBA32, false)
            {
                filterMode = FilterMode.Point,
                wrapMode = TextureWrapMode.Clamp
            };
            _pixels = new Color32[_textureWidth * _textureHeight];
            // 1 pixel per unit -> 1 pixel per cell, a tight outline would follow the still empty texture -> FullRect.
            // The pivot is a share of the size, in the pixel of the cell (0, 0) -> it lies on the light at the origin of the grid.
            _light.lightCookieSprite = Sprite.Create(
                _texture,
                new Rect(0, 0, _textureWidth, _textureHeight),
                new Vector2((float)_origin.x / _textureWidth, (float)_origin.y / _textureHeight),
                1,
                0,
                SpriteMeshType.FullRect
            );
            for (int x = 0; x < _textureWidth; x++)
            {
                for (int y = 0; y < _origin.y + _world.Height; y++)
                {
                    _darkness.SetTile((Vector3Int)(new Vector2Int(x, y) - _origin), _darknessTile);
                    _drawnDarkness[x, y] = 1f;
                }
            }
            // Daylight never changes -> every cell is drawn once here, later only the cells the lights reach
            for (int x = 0; x < _textureWidth; x++)
            {
                for (int y = 0; y < _textureHeight; y++)
                {
                    DrawCell(new Vector2Int(x, y) - _origin);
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
            // Below full daylight each row is one more rock block for the light
            int rocks = depth - _fullDaylightDepth + 1;
            return rocks < _brightnessThroughRock.Length ? _brightnessThroughRock[rocks] : 0f;
        }

        private void AddTorchLight(Vector2Int torch, Color warm)
        {
            // Noise rows more than 1 apart barely match -> torches side by side flicker on their own
            AddLight(
                CenterOf(torch),
                _torchRadius * _torches.RadiusShareOf(torch),
                FlickerOf(torch.x * 1.7f + torch.y * 2.9f),
                warm
            );
        }

        // Raises the brightness of each cell the light reaches by distance and rock blocks on the way
        private void AddLight(Vector2 center, float radius, float flicker, Color tint)
        {
            // Search by rock blocks on the way: first every cell reached through dug cells only, then behind 1 block.
            // A cell found again behind fewer blocks moves to the queue of that count, its old entry is skipped.
            _rockCounts.Clear();
            var start = Vector2Int.FloorToInt(center);
            _rockCounts[start] = 0;
            _queues[0].Enqueue(start);
            for (int rocks = 0; rocks < _queues.Length; rocks++)
            {
                while (_queues[rocks].Count > 0)
                {
                    Vector2Int cell = _queues[rocks].Dequeue();
                    if (_rockCounts[cell] < rocks)
                    {
                        continue;
                    }
                    bool isInRadius = Vector2.Distance(CenterOf(cell), center) <= radius;
                    float brightness = (isInRadius ? 1f : _falloffBrightness) * _brightnessThroughRock[rocks];
                    Vector2Int pixel = cell + _origin;
                    // The strongest light gives the cell its brightness and tint, lights do not add up
                    if (brightness > _brightness[pixel.x, pixel.y])
                    {
                        _brightness[pixel.x, pixel.y] = brightness;
                        // Only the light texture flickers -> the darkness block changes only when a light moves
                        _tints[pixel.x, pixel.y] = tint * flicker;
                        _litCells.Add(cell);
                    }
                    // The cell itself does not dim its own light, only the cells behind it
                    int nextRocks = rocks + (_rubbleFalls.LooksEmpty(cell) ? 0 : 1);
                    if (nextRocks == _queues.Length)
                    {
                        continue;
                    }
                    foreach (Vector2Int side in World.Sides)
                    {
                        Vector2Int next = cell + side;
                        // The margin is rock like the world -> darkness never covers the part of the miner that reaches into it
                        Vector2Int nextPixel = next + _origin;
                        bool isOnTexture = nextPixel.x >= 0 && nextPixel.x < _textureWidth
                            && nextPixel.y >= 0 && nextPixel.y < _textureHeight;
                        if (!isOnTexture || Vector2.Distance(CenterOf(next), center) > radius + _falloffBlocks)
                        {
                            continue;
                        }
                        if (!_rockCounts.TryGetValue(next, out int known) || nextRocks < known)
                        {
                            _rockCounts[next] = nextRocks;
                            _queues[nextRocks].Enqueue(next);
                        }
                    }
                }
            }
        }

        // Draws the cells the lights reach now or reached last frame, then puts this frame's cells back to daylight
        private void Draw()
        {
            // Last frame's cells are drawn too -> a cell the light left shows daylight again
            foreach (Vector2Int cell in _lastLitCells)
            {
                DrawCell(cell);
            }
            foreach (Vector2Int cell in _litCells)
            {
                DrawCell(cell);
            }
            _texture.SetPixels32(_pixels);
            _texture.Apply();
            // The lights of the next frame start from daylight
            foreach (Vector2Int cell in _litCells)
            {
                Vector2Int pixel = cell + _origin;
                _brightness[pixel.x, pixel.y] = _daylight[pixel.x, pixel.y];
                _tints[pixel.x, pixel.y] = Color.white;
            }
            // Swap -> this frame's cells become last frame's, the other list is emptied for the next frame
            (_litCells, _lastLitCells) = (_lastLitCells, _litCells);
            _litCells.Clear();
        }

        // Brightness of one cell into the light texture, its darkness block only when its alpha changed
        private void DrawCell(Vector2Int cell)
        {
            Vector2Int pixel = cell + _origin;
            // Color converts to Color32 on its own, each channel rounded to 0 to 255
            Color color = _tints[pixel.x, pixel.y] * _brightness[pixel.x, pixel.y];
            _pixels[pixel.y * _textureWidth + pixel.x] = new Color(color.r, color.g, color.b, 1f);
            // The sky rows have no darkness block
            if (cell.y >= _world.Height)
            {
                return;
            }
            float alpha = _brightness[pixel.x, pixel.y] > 0 ? (1 - _brightness[pixel.x, pixel.y]) * _darknessBlend : 1f;
            if (alpha != _drawnDarkness[pixel.x, pixel.y])
            {
                _darkness.SetColor((Vector3Int)cell, new Color(1, 1, 1, alpha));
                _drawnDarkness[pixel.x, pixel.y] = alpha;
            }
        }

        // Only brightness flickers, the radius stays -> the edges of the steps of light stand still
        private float FlickerOf(float noiseRow)
        {
            return 1f - Flicker.LossAt(Time.time, noiseRow);
        }

        private static Vector2 CenterOf(Vector2Int cell)
        {
            return cell + new Vector2(0.5f, 0.5f);
        }
    }
}
