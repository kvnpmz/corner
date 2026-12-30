namespace Gia;

/// Start a film with the same empty production as a plain fork.
public static class New
{
    public static Result Run(Context ctx) => Fork.Claim(ctx,ctx.Parse("dry-run"));
}
