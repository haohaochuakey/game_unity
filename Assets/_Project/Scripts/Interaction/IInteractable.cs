namespace TheLastRoom.Interaction
{
    /// <summary>A world object the player can focus and use.</summary>
    public interface IInteractable
    {
        string Prompt { get; }
        bool IsAvailable { get; }
        void Interact();
    }
}
