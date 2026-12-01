using TMPro;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the money in the wallet in the HUD, the amount briefly grows on every change</summary>
    public class MoneyView : MonoBehaviour
    {
        [SerializeField] private Wallet _wallet;
        [Tooltip("Money in the wallet, for example 1050")]
        [SerializeField] private TMP_Text _value;
        [Tooltip("Size of the amount at the top of the pulse, 1 is the normal size")]
        [SerializeField] private float _pulseScale = 1.25f;
        [Tooltip("Time to grow from the normal size to the top of the pulse, in seconds")]
        [SerializeField] private float _growTime = 0.1f;
        [Tooltip("Time to shrink from the top of the pulse back to the normal size, in seconds")]
        [SerializeField] private float _shrinkTime = 0.25f;

        private float _scale = 1f;
        private bool _isGrowing;

        private void OnEnable()
        {
            _wallet.MoneyChanged += OnMoneyChanged;
        }

        // The wallet announces only a change -> the view draws the starting money itself, without a pulse
        private void Start()
        {
            Draw();
        }

        // Unscaled time -> the pulse runs also over the shop, where the game stands
        private void Update()
        {
            if (!_isGrowing && _scale == 1f)
            {
                return;
            }
            float step = (_pulseScale - 1f) * Time.unscaledDeltaTime;
            if (_isGrowing)
            {
                _scale = Mathf.MoveTowards(_scale, _pulseScale, step / _growTime);
                _isGrowing = _scale < _pulseScale;
            }
            else
            {
                _scale = Mathf.MoveTowards(_scale, 1f, step / _shrinkTime);
            }
            _value.rectTransform.localScale = new Vector3(_scale, _scale, 1f);
        }

        private void OnDisable()
        {
            _wallet.MoneyChanged -= OnMoneyChanged;
        }

        // A change while shrinking grows again from the current size -> quick purchases never jump back to 1
        private void OnMoneyChanged()
        {
            Draw();
            _isGrowing = true;
        }

        private void Draw()
        {
            _value.text = _wallet.Money.ToString();
        }
    }
}
