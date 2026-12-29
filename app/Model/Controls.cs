using System.Text.Json.Nodes;
using static Gia.Model;

namespace Gia;

/// Coupe joints in degrees and distance driven in metres.
public readonly record struct Controls(double WheelSpin = 0, double FrontSteer = 0, double DoorLeft = 0,
                                       double DoorRight = 0, double BootAngle = 0, double Travel = 0)
{
    public static Controls From(JsonObject obj) =>
        new(obj.N("wheel_spin"), obj.N("front_steer"), obj.N("door_left"),
            obj.N("door_right"), obj.N("boot_angle"), obj.N("travel"));

    /// Resolve one moving joint in the car's frame.
    public Mat Rotation(string joint)
    {
        bool wheel = joint.StartsWith("wheel_", StringComparison.Ordinal);
        if (wheel || joint.StartsWith("brake_", StringComparison.Ordinal))
        {
            double steer = joint.Contains("_front_", StringComparison.Ordinal) ? FrontSteer : 0;
            double spin = wheel ? WheelSpin + Deg(Travel / PinkCoupe.Part(joint).Pivot.Y) : 0;
            return Ry(steer) * Rx(spin);
        }
        if (joint == "door_L") return Ry(-DoorLeft);
        if (joint == "door_R") return Ry(DoorRight);
        if (joint == "boot") return Rx(BootAngle);
        if (joint == "steering")
        {
            var tilt = Rx(PinkCoupe.SteeringTilt);
            return tilt * Rz(-3 * FrontSteer) * tilt.T;
        }
        return Mat.Identity;
    }
}
