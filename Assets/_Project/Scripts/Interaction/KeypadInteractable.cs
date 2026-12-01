using System;

namespace TheLastRoom.Interaction
{
    public sealed class KeypadInteractable : InteractableBase
    {
        public event Action Interacted;

        private bool granted;

        public override bool IsAvailable => base.IsAvailable && !granted;

        private void Awake()
        {
            SetPrompt("Dùng bàn phím cửa");
        }

        public void MarkGranted()
        {
            granted = true;
            SetPrompt("Bàn phím - đã mở khóa");
        }

        protected override void OnInteract()
        {
            Interacted?.Invoke();
        }
    }
}
