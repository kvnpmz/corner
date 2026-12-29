namespace Gia;

public sealed partial class FilmLua
{
    private readonly List<Rng> streams = [];

    private void Draw(string name)
    {
        if (name == "rng")
        {
            if (streams.Count >= 65536) throw new InvalidDataException("Too many random generators in one film state");
            streams.Add(new Rng(checked((ulong)Integer(2))));
            lua.PushInteger(streams.Count - 1);
            return;
        }

        var rng = streams[checked((int)Integer(2))];
        Action draw;
        int shape;
        switch (name)
        {
            case "raw":
                lua.PushInteger(unchecked((long)rng.Raw()));
                return;
            case "random":
                draw = () => lua.PushNumber(rng.Random());
                shape = 3;
                break;
            case "standard_normal":
                draw = () => lua.PushNumber(rng.StandardNormal());
                shape = 3;
                break;
            case "uniform":
                double low = Number(3), high = Number(4);
                draw = () => lua.PushNumber(rng.Uniform(low, high));
                shape = 5;
                break;
            case "normal":
                double loc = Number(3), scale = Number(4);
                draw = () => lua.PushNumber(rng.Normal(loc, scale));
                shape = 5;
                break;
            case "integers":
                long first = Integer(3), stop = Integer(4);
                draw = () => lua.PushInteger(rng.Integers(first, stop));
                shape = 5;
                break;
            case "beta":
                double a = Number(3), b = Number(4);
                draw = () => lua.PushNumber(rng.Beta(a, b));
                shape = 5;
                break;
            case "choice":
                bool list = lua.IsTable(3);
                int population = list ? Size(3) : checked((int)Integer(3));
                int[]? picks = null;
                int cursor = 0;
                if (!lua.IsNoneOrNil(4) && !lua.IsNoneOrNil(5) && !lua.ToBoolean(5))
                {
                    int size = checked((int)Integer(4));
                    memory.Reserve(20L * size);
                    picks = rng.Choice(population, size, false);
                }
                draw = () =>
                {
                    int pick = picks == null ? rng.Choice(population) : picks[cursor++];
                    if (list) lua.RawGetInteger(3, pick + 1);
                    else lua.PushInteger(pick);
                };
                shape = 4;
                break;
            default: throw new InvalidOperationException($"Unknown distribution {name}");
        }
        if (lua.IsNoneOrNil(shape))
        {
            draw();
            return;
        }

        int[] dimensions;
        if (lua.IsTable(shape))
        {
            int rank = Size(shape);
            if (rank is < 1 or > 8) throw new InvalidDataException("Use one to eight random array dimensions");
            dimensions = new int[rank];
            for (var i = 0; i < rank; i++)
            {
                lua.RawGetInteger(shape, i + 1);
                dimensions[i] = checked((int)Integer(-1));
                lua.Pop(1);
            }
        }
        else dimensions = [checked((int)Integer(shape))];

        long count = 1, bytes = 0;
        foreach (int extent in dimensions)
        {
            if (extent < 0) throw new InvalidDataException("Array size cannot be negative");
            bytes = checked(bytes + count * (128L + 16L * extent));
            count = checked(count * extent);
        }
        memory.Reserve(bytes);
        Fill(0);

        void Fill(int depth)
        {
            var length = dimensions[depth];
            ArrayTable(length);
            for (var i = 1; i <= length; i++)
            {
                if (depth + 1 == dimensions.Length) draw();
                else Fill(depth + 1);
                lua.RawSetInteger(-2, i);
            }
        }
    }
}
