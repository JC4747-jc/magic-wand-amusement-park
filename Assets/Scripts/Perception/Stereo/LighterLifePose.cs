using UnityEngine;
using static UnityEngine.Mathf;

namespace Perception
{
    public sealed partial class LighterLifeMesh
    {
        static readonly Color32 Ink = new(23, 25, 47, 52), Rubber = new(43, 41, 67, 115);
        static readonly Color32 Cream = new(255, 244, 211, 100), White = new(255, 255, 255, 42);
        static readonly Color32 Red = new(236, 57, 47, 178), Sole = new(115, 33, 42, 60);
        static readonly Color32 Gold = new(255, 173, 38, 180), Blush = new(255, 113, 100, 24);

        void Socket(Vector3 centre)
        {
            Ball(centre, .030f, .030f, .030f, Ink);
            Ball(centre - Vector3.forward * .018f, .020f, .020f, .015f, Gold);
            Ball(centre - Vector3.forward * .027f, .010f, .010f, .008f, Rubber);
        }

        void Arm(int s, float half, LighterLifeMotion m, Vector3 stride, Vector3 drag)
        {
            float t = m.Clock, step = s * Sin(m.Phase);
            float breath = Sin(t * 3.2f + .38f * s);
            float kick = Sin(t * 13 + s * 1.3f);
            float balance = m.Reach;
            Vector3 shoulder = new(s * (half - .009f), .39f + .009f * breath, -.046f);
            Vector3 hand = new(s * (half + .145f + .018f * breath), .22f + .015f * breath, -.09f);
            hand -= m.Gait * (.104f * step + .057f * m.Sprint) * stride;
            hand.y += m.Gait * (.074f + .047f * Abs(step)) + m.Sprint * .06f;
            hand = Vector3.Lerp(hand, new Vector3(s * (half + .108f), .418f, -.294f)
                + stride * .117f, m.Brace);
            hand = Vector3.Lerp(hand, new Vector3(s * (half + .182f), .55f + .091f * kick,
                -.115f + .06f * Cos(t * 12 + s)), m.Air);
            hand = Vector3.Lerp(hand, new Vector3(s * (half + .279f), .436f + s * m.Tilt * .0034f
                + .09f * m.Fear, -.073f), balance);
            hand = Vector3.Lerp(hand, new Vector3(s * (half + .183f), .39f + .176f * Sin(19 * t + s),
                -.121f + .07f * Cos(t * 18)), m.Shake);
            hand += drag * (.065f + .075f * m.Shake);
            hand.y -= m.Impact * .081f + m.Sleep * .035f;
            hand.x = s * Max(s * hand.x, half + .067f);
            Vector3 elbow = (hand + shoulder) * .5f + new Vector3(
                s * (.091f - balance * .082f), -.08f + m.Gait * .04f, .066f);
            Vector3 axis = (hand - elbow).normalized;
            if (axis.sqrMagnitude < .1f) axis = Vector3.down;
            Curve(shoulder, elbow, hand, .021f, Rubber);
            Socket(shoulder);
            // Finger ends, thumb and striped cuff share the wrist's rotation.
            Quaternion glove = Quaternion.FromToRotation(Vector3.down, axis);
            Vector3 wrist = hand - .06f * axis;
            Ball(wrist - .015f * axis, .044f, .024f, .04f, Gold, glove);
            Ball(wrist, .046f, .02f, .043f, Cream, glove);
            Ball(hand, .061f, .058f, .047f, Cream, glove);
            for (int finger = -1; finger <= 1; finger++)
            {
                Vector3 tip = hand + glove * new Vector3(finger * .031f, -.035f + .008f * Abs(finger), -.009f);
                Ball(tip, .0245f, .035f, .036f, White, glove);
            }
            Ball(hand + glove * new Vector3(-s * .048f, .005f, -.021f), .028f, .037f, .031f, Cream, glove);
        }

        void Leg(int s, float half, LighterLifeMotion m, Vector3 stride, Vector3 drag)
        {
            float step = s * Sin(m.Phase), swing = Max(0, s * Cos(m.Phase));
            Vector3 hip = new(s * (half - .045f), .139f - .037f * m.Impact, -.067f);
            Vector3 foot = new(s * (half + .053f + m.Impact * .077f), .057f, -.085f);
            foot += stride * (m.Gait * step * (.093f + m.Sprint * .04f));
            foot.y += swing * (.082f + .066f * m.Sprint) * m.Gait;
            foot.x = s * Max(s * foot.x, .101f);
            foot.y += Max(0, -s * m.Tilt) * .0032f * m.Reach;
            Vector3 dangling = new(s * (.158f + .049f * step), -.074f + .064f * step, -.067f - step * .102f);
            foot = Vector3.Lerp(foot, dangling, m.Air);
            foot += m.Air * (drag * .107f + new Vector3(.072f * m.Shake * Sin(m.Clock * 18), 0, 0));
            foot.y = Max(foot.y, .053f - .226f * m.Air);
            Vector3 knee = (hip + foot) * .5f + new Vector3(s * (.059f + .044f * m.Impact),
                .06f * (1 - m.Air) + m.Impact * .035f, -.043f - m.Impact * .082f);
            Curve(hip, knee, foot, .024f, Rubber);
            Socket(hip);
            Quaternion shoe = Quaternion.Euler(10 * swing * m.Gait + 19 * m.Air * step, -s * 24, -s * 8 * m.Air);
            Vector3 At(float y, float z) => foot + shoe * new Vector3(0, y, z);
            Ball(At(.048f, .015f), .048f, .028f, .045f, Gold, shoe);
            Ball(At(-.039f, -.014f), .083f, .017f, .116f, Sole, shoe);
            Ball(At(-.027f, -.016f), .086f, .022f, .118f, Cream, shoe);
            Ball(At(.001f, -.015f), .08f, .046f, .11f, Red, shoe);
            Ball(At(.018f, .021f), .067f, .05f, .069f, Red, shoe);
            Ball(At(-.005f, -.089f), .069f, .034f, .047f, Cream, shoe);
            Ball(At(.041f, -.037f), .046f, .009f, .012f, White, shoe);
            Ball(At(.050f, -.015f), .04f, .009f, .012f, White, shoe);
        }

        void Face(LighterLifeMotion m, float half, Vector3 stride)
        {
            float t = m.Clock;
            float blink = 1 - SmoothStep(0, 1, InverseLerp(.015f, .089f, Abs(Repeat(t + .84f, 3.23f) - 2.55f)));
            float worry = Max(m.Fear, Max(m.Air, m.Brace));
            float surprise = Max(worry, m.Shake);
            float yawn = m.Sleep * Pow(Max(0, Cos((t - 9.4f) * 1.63f)), 2);
            float close = Max(blink, Max(m.Impact, Max(m.Exhale, m.Sleep * .94f))) *
                (1 - InverseLerp(.06f, .32f, m.Shake));
            float rise = .009f * Sin(t * 3.2f) + m.Gait * .009f * Abs(Sin(m.Phase)) - .025f * m.Impact;
            float eyeY = .584f + rise - .02f * m.Sleep;
            float look = .013f * (stride.x * m.Gait + Sin(t * 2.1f) * .36f);
            for (int s = -1; s <= 1; s += 2)
            {
                float x = s * half * .444f;
                float brow = eyeY + .101f + .023f * surprise - .026f * m.Sleep;
                float angle = .019f * (worry - m.Sprint);
                Curve(new Vector3(x - s * .041f, brow + angle, -.09f),
                    new Vector3(x, brow + .035f + .01f * Sin(4 * t + s), -.103f),
                    new Vector3(x + s * .04f, brow - angle, -.09f), .011f, Ink, .74f);
                Ball(new Vector3(half * s * .735f, eyeY - .086f, -.08f), .029f, .013f, .011f, Blush);
                if (close > .86f && m.Shake < .4f)
                {
                    Curve(new Vector3(x - .045f, eyeY, -.092f),
                        new Vector3(x, eyeY + (m.Sleep > .5f ? -.036f : .038f), -.114f),
                        new Vector3(x + .045f, eyeY, -.092f), .01f, Ink, .62f);
                    continue;
                }
                float openness = Max(.19f, 1 - close * .89f);
                float w = half * .385f, h = (.076f + .008f * surprise) * openness;
                Ball(new Vector3(x, eyeY, -.084f), w + .006f, h + .006f, .032f, Ink);
                Ball(new Vector3(x, eyeY, -.092f), w, h, .029f, White);
                if (m.Shake > .4f)
                {
                    Vector3 prev = new(x, eyeY, -.128f);
                    for (int j = 1; j <= 18; j++)
                    {
                        float a = j * .56f + t * 8;
                        Vector3 p = new(x + j * .00215f * Cos(a), eyeY + j * .0027f * Sin(a), -.128f);
                        Curve(prev, (prev + p) * .5f, p, .0053f, Ink);
                        prev = p;
                    }
                    continue;
                }
                float px = x - .006f * s + look;
                float py = eyeY - .006f * openness;
                float r = w * (.61f - .18f * surprise);
                Ball(new Vector3(px, py, -.119f), r, r * 1.45f * openness, .013f, Ink);
                Ball(new Vector3(px - .008f, py + .015f * openness, -.132f), .009f, .012f * openness, .004f, White);
                Ball(new Vector3(px + .008f, py - .013f * openness, -.132f), .004f, .005f * openness, .003f, White);
            }
            float y = eyeY - .139f;
            float gape = Max(yawn, Max(surprise, Max(m.Exhale, m.Gait * .77f)));
            if (gape > .28f)
            {
                float w = Lerp(.064f, .031f, Max(surprise, Max(yawn, m.Exhale)));
                float h = .011f + .038f * gape;
                Ball(new Vector3(0, y, -.088f), w, h, .014f, Ink);
                Ball(new Vector3(0, y - h * .50f, -.10f), w * .61f, h * .32f, .006f, Blush);
                if (m.Gait > .6f && surprise < .5f)
                    Ball(new Vector3(0, y + h * .57f, -.1f), w * .67f, h * .21f, .005f, White);
            }
            else
            {
                float smile = .044f - .034f * m.Sleep - .069f * m.Reach;
                Curve(new Vector3(-.057f, y, -.089f), new Vector3(0, y - smile, -.111f),
                    new Vector3(.057f, y, -.089f), .009f, Ink, .72f);
            }
        }
    }
}
