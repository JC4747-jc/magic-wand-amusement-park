using UnityEngine;

namespace Perception
{
    // World-space input in metres. A head turn must not become a step or a shake.
    public sealed class LighterLifeMotion
    {
        public enum Mood { Idle, Sleepy, Walk, Run, Brake, Balance, Alarm, Lifted, Dizzy, Land, Relief }
        public Mood State { get; private set; }
        public float Clock { get; private set; }
        public float Phase { get; private set; }
        public float Tilt { get; private set; }
        public float Gait, Sprint, Air, Shake, Brace, Impact, Reach, Fear, Sleep, Exhale;
        public Vector3 Stride, Drag;

        float still, stop, landing, relief, dizzy, reversalAge, distance, speedPeak;
        bool initialized, raised, moving, leaning, running;
        Vector3 previous, velocity, lastDirection, lastTravel;
        int reversals;

        static float Follow(float a, float b, float dt, float rate = 13f) =>
            Mathf.Lerp(a, b, 1 - Mathf.Exp(-dt * rate));

        public void Reset()
        {
            initialized = raised = moving = leaning = running = false;
            State = Mood.Idle;
            Clock = Phase = Tilt = still = stop = landing = relief = dizzy = reversalAge = distance = speedPeak = 0;
            Gait = Sprint = Air = Shake = Brace = Impact = Reach = Fear = Sleep = Exhale = 0;
            velocity = lastDirection = lastTravel = Stride = Drag = Vector3.zero;
            reversals = 0;
        }

        public void Step(Vector3 bottom, float tableY, float leanDegrees, float dt)
        {
            if (dt <= 0) return;
            Vector3 delta = bottom - previous;
            if (!initialized || dt > .18f || delta.sqrMagnitude > .12f * .12f)
            {
                Reset();
                initialized = true;
                delta = Vector3.zero;
                dt = Mathf.Min(dt, .033f);
                raised = bottom.y - tableY > .024f;
                Tilt = leanDegrees;
            }
            previous = bottom;
            Clock += dt;
            Tilt = Follow(Tilt, leanDegrees, dt, 21);
            Vector3 old = velocity;
            velocity = Vector3.Lerp(old, Vector3.ClampMagnitude(delta / dt, 1.65f), 1 - Mathf.Exp(-dt * 15));
            Vector3 horizontal = Vector3.ProjectOnPlane(velocity, Vector3.up);
            float speed = horizontal.magnitude;
            // Track direction reversals only after a substantial stroke. The
            // visual tracker sometimes delivers small corrections in bursts.
            reversalAge += dt;
            if (reversalAge > .43f) { reversals = 0; lastDirection = Vector3.zero; distance = 0; }
            if (velocity.magnitude > .14f)
            {
                Vector3 direction = velocity.normalized;
                if (lastDirection == Vector3.zero) lastDirection = direction;
                if (Vector3.Dot(direction, lastDirection) < -.52f)
                {
                    if (distance > .020f) reversals++;
                    if (reversals >= 2) dizzy = .88f;
                    lastDirection = direction;
                    distance = 0;
                }
                distance += velocity.magnitude * dt;
                reversalAge = 0;
            }

            bool wasMoving = moving, wasRaised = raised, wasLeaning = leaning;
            raised = bottom.y - tableY > (raised ? .012f : .024f);
            leaning = Mathf.Abs(Tilt) > (leaning ? 9 : 14);
            moving = speed > (moving ? .021f : .043f);
            running = moving && speed > (running ? .145f : .205f);
            if (speed > .035f) lastTravel = horizontal.normalized;
            speedPeak = Mathf.Max(speed, speedPeak - dt * .42f);
            if (wasMoving && !moving && speedPeak > .085f && !raised) stop = .33f;
            if (wasRaised && !raised) landing = .41f;
            if (wasLeaning && !leaning || dizzy > 0 && dizzy <= dt || landing > 0 && landing <= dt)
                relief = .66f;
            if (moving || raised || leaning) relief = stop = 0;
            still = !moving && !raised && !leaning && dizzy <= 0 ? still + dt : 0;

            State = dizzy > 0 ? Mood.Dizzy : Mathf.Abs(Tilt) > 31 ? Mood.Alarm :
                leaning ? Mood.Balance : raised ? Mood.Lifted : landing > 0 ? Mood.Land :
                stop > 0 ? Mood.Brake : running ? Mood.Run : moving ? Mood.Walk :
                relief > 0 ? Mood.Relief : still > 8 ? Mood.Sleepy : Mood.Idle;
            float activity = moving && !raised && !leaning ? 1 : 0;
            Gait = Follow(Gait, activity, dt);
            Sprint = Follow(Sprint, running ? 1 : 0, dt);
            Air = Follow(Air, raised ? 1 : 0, dt);
            Shake = Follow(Shake, dizzy > 0 ? 1 : 0, dt);
            Brace = Follow(Brace, stop > 0 ? 1 : 0, dt, 20);
            Impact = Follow(Impact, landing > 0 ? landing / .41f : 0, dt, 25);
            Reach = Follow(Reach, leaning ? 1 : 0, dt);
            Fear = Follow(Fear, Mathf.InverseLerp(13, 32, Mathf.Abs(Tilt)), dt);
            Sleep = Follow(Sleep, State == Mood.Sleepy ? 1 : 0, dt, still > 8 ? 2 : 15);
            Exhale = Follow(Exhale, State == Mood.Relief ? 1 : 0, dt);
            Stride = Vector3.Lerp(Stride, lastTravel, 1 - Mathf.Exp(-dt * 17));
            Drag = Vector3.Lerp(Drag, Vector3.ClampMagnitude((old - velocity) / (dt * 4), 1), 1 - Mathf.Exp(-dt * 15));
            Phase += dt * Mathf.PI * 2 * (raised ? 2.2f : Mathf.Clamp(speed / .085f, 1.05f, 3.65f));
            stop -= dt;
            landing -= dt;
            dizzy -= dt;
            relief -= dt;
        }
    }
}
