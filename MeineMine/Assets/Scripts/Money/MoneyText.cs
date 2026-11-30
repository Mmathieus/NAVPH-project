using UnityEngine;

namespace MeineMine
{
    /// <summary>Money in a text of TextMeshPro: the coin of the HUD before the amount</summary>
    public static class MoneyText
    {
        // Sprite of the coin in CoinIconText, the text has that sprite asset in its Extra Settings
        private const string Coin = "CoinIcon_0";

        public static string Of(int amount)
        {
            return Of(amount, Color.white);
        }

        /// <summary>The coin multiplied by the tint -> on a disabled button it dims with the letters</summary>
        public static string Of(int amount, Color tint)
        {
            return $"<sprite name=\"{Coin}\" color=#{ColorUtility.ToHtmlStringRGB(tint)}>{amount}";
        }
    }
}
