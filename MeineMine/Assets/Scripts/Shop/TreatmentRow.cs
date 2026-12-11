using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows the health on the shop screen and the button that pays for the treatment</summary>
    public class TreatmentRow : MonoBehaviour
    {
        [SerializeField] private Shop _shop;
        [SerializeField] private Health _health;
        [Tooltip("Points of health out of full, for example 80/100")]
        [SerializeField] private TMP_Text _points;
        [Tooltip("Pays for the treatment, disabled at full health or without money")]
        [SerializeField] private Button _treatButton;
        [Tooltip("Price of the treatment from the shop, on the treat button")]
        [SerializeField] private TMP_Text _price;

        private void OnEnable()
        {
            _treatButton.onClick.AddListener(OnTreatClicked);
        }

        private void OnDisable()
        {
            _treatButton.onClick.RemoveListener(OnTreatClicked);
        }

        public void Show()
        {
            _points.text = $"{_health.Points}/{_health.MaxPoints}";
            // A disabled button shows what the full treatment costs, a 0 would look free
            _price.text = _shop.TreatmentPrice.ToString();
            _treatButton.interactable = _shop.CanTreat;
        }

        // A disabled button cannot be clicked -> health is not full and the money covers at least one point
        private void OnTreatClicked()
        {
            _shop.Treat();
        }
    }
}
