using TMPro;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the money in the wallet in the HUD</summary>
    public class MoneyView : MonoBehaviour
    {
        [SerializeField] private Wallet _wallet;
        [Tooltip("Money in the wallet, for example 1050")]
        [SerializeField] private TMP_Text _value;

        private void OnEnable()
        {
            _wallet.MoneyChanged += OnMoneyChanged;
        }

        // The wallet announces only a change -> the view draws the starting money itself
        private void Start()
        {
            OnMoneyChanged();
        }

        private void OnDisable()
        {
            _wallet.MoneyChanged -= OnMoneyChanged;
        }

        private void OnMoneyChanged()
        {
            _value.text = _wallet.Money.ToString();
        }
    }
}
