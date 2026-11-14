using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the spoil heap in the stage that matches the spoil unloaded in the warehouse</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class SpoilHeapView : MonoBehaviour
    {
        [SerializeField] private Warehouse _warehouse;
        [Tooltip("From the empty heap to the biggest, the empty one may have no sprite")]
        [SerializeField] private Sprite[] _stages;
        [Tooltip("Pieces of spoil for each next stage, one starting basket")]
        [SerializeField] private int _piecesPerStage = 20;

        private SpriteRenderer _renderer;

        private void Awake()
        {
            _renderer = GetComponent<SpriteRenderer>();
        }

        private void OnEnable()
        {
            _warehouse.BasketUnloaded += OnBasketUnloaded;
        }

        // The warehouse announces only an unloading -> the heap draws the empty stage at the start itself
        private void Start()
        {
            OnBasketUnloaded();
        }

        private void OnDisable()
        {
            _warehouse.BasketUnloaded -= OnBasketUnloaded;
        }

        private void OnBasketUnloaded()
        {
            // The first spoil founds the heap, every further full stage of pieces adds one up to the biggest
            int spoil = _warehouse.SpoilCount;
            int stage = spoil == 0 ? 0 : Mathf.Min(1 + spoil / _piecesPerStage, _stages.Length - 1);
            _renderer.sprite = _stages[stage];
        }
    }
}
