using System.Collections.Generic;
using UnityEngine;
using TheLastRoom.Interaction;

namespace TheLastRoom.Player
{
    /// <summary>
    /// Focuses the interactable nearest the reticle. A short aim-assist cone replaces
    /// pixel-perfect raycasts, and every query is refreshed on the frame it is used so
    /// the prompt never lags one frame behind the camera.
    /// </summary>
    [DefaultExecutionOrder(50)]
    public sealed class PlayerInteractor : MonoBehaviour
    {
        public float reach = 3.2f;

        /// <summary>Metres of forgiveness right in front of the player.</summary>
        public float nearForgiveness = 0.1f;

        /// <summary>Metres of forgiveness at the end of the reach.</summary>
        public float farForgiveness = 0.45f;

        public LayerMask mask = ~(1 << 2);

        private Transform view;
        private int refreshedFrame = -1;

        public InteractableBase Current { get; private set; }
        public Vector3 FocusPoint { get; private set; }
        public float FocusDistance { get; private set; }

        private void Awake()
        {
            if (view == null)
            {
                view = transform;
            }
        }

        private void Update()
        {
            Refresh();
        }

        /// <summary>Re-selects the focused object. Safe to call several times a frame.</summary>
        public void Refresh(bool force = false)
        {
            if (!force && Time.frameCount == refreshedFrame)
            {
                return;
            }

            refreshedFrame = Time.frameCount;
            Current = null;

            if (!isActiveAndEnabled || view == null)
            {
                return;
            }

            Vector3 origin = view.position;
            Vector3 forward = view.forward;

            float bestScore = float.MaxValue;
            InteractableBase best = null;
            Vector3 bestPoint = Vector3.zero;
            float bestDistance = 0f;

            if (Physics.Raycast(origin, forward, out RaycastHit centreHit, reach, mask,
                    QueryTriggerInteraction.Ignore))
            {
                var direct = centreHit.collider.GetComponentInParent<InteractableBase>();
                if (direct != null && direct.IsAvailable)
                {
                    best = direct;
                    bestPoint = centreHit.point;
                    bestDistance = centreHit.distance;
                    bestScore = -1f;
                }
            }

            IReadOnlyList<InteractableBase> all = InteractableBase.All;
            for (int i = 0; i < all.Count; i++)
            {
                InteractableBase candidate = all[i];
                if (!candidate.IsAvailable)
                {
                    continue;
                }

                Bounds bounds = candidate.FocusBounds;
                float along = Vector3.Dot(bounds.center - origin, forward);
                float extent = bounds.extents.magnitude;
                if (along < -extent || along > reach + extent)
                {
                    continue;
                }

                Vector3 onRay = origin + forward * Mathf.Clamp(along, 0f, reach);
                Vector3 closest = bounds.ClosestPoint(onRay);
                float offset = Vector3.Distance(closest, onRay);
                float distance = Vector3.Distance(origin, closest);
                if (distance > reach)
                {
                    continue;
                }

                float tolerance = Mathf.Lerp(nearForgiveness, farForgiveness, distance / reach);
                if (offset > tolerance)
                {
                    continue;
                }

                if (!HasLineOfSight(origin, closest, candidate))
                {
                    continue;
                }

                float score = offset / tolerance;
                if (score < bestScore)
                {
                    bestScore = score;
                    best = candidate;
                    bestPoint = closest;
                    bestDistance = distance;
                }
            }

            if (best == null)
            {
                return;
            }

            Current = best;
            FocusPoint = bestPoint;
            FocusDistance = bestDistance;
        }

        /// <summary>Uses whatever is under the reticle right now. Returns false when nothing is focused.</summary>
        public bool Interact()
        {
            Refresh(true);
            if (Current == null)
            {
                return false;
            }

            Current.Interact();
            return true;
        }

        private bool HasLineOfSight(Vector3 origin, Vector3 target, InteractableBase candidate)
        {
            Vector3 delta = target - origin;
            float distance = delta.magnitude;
            if (distance < 0.02f)
            {
                return true;
            }

            if (!Physics.Raycast(origin, delta / distance, out RaycastHit hit, distance + 0.05f, mask,
                    QueryTriggerInteraction.Ignore))
            {
                return true;
            }

            return hit.collider.GetComponentInParent<InteractableBase>() == candidate;
        }
    }
}
