using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;

namespace Gia;

internal sealed partial class Symbols
{
    static string Parents(SyntaxNode node) => string.Join('.',node.Ancestors().Select(outer=>outer switch
    {
        BaseTypeDeclarationSyntax type=>type.Identifier.ValueText,
        MethodDeclarationSyntax method=>method.Identifier.ValueText,
        ConstructorDeclarationSyntax ctor=>ctor.Identifier.ValueText,
        LocalFunctionStatementSyntax function=>function.Identifier.ValueText,
        _=>null
    }).OfType<string>().Reverse());

    /// Use the same C# syntax reader as the SDK without compiling a source file.
    void CSharp(string source,bool calls)
    {
        var tree=CSharpSyntaxTree.ParseText(source,path:FileName);
        var unit=tree.GetCompilationUnitRoot();
        var error=tree.GetDiagnostics().FirstOrDefault(d=>d.Severity==DiagnosticSeverity.Error);
        if (error!=null)
            throw Failure.Usage($"{FileName}:{error.Location.GetLineSpan().StartLinePosition.Line+1} {error.GetMessage()}");
        int Line(int pos)=>tree.GetLineSpan(new(pos,0)).StartLinePosition.Line+1;
        foreach (var directive in unit.DescendantNodes().OfType<UsingDirectiveSyntax>())
            Imports.Add(new(Line(directive.SpanStart),One(directive.ToString()),directive.Name?.ToString()??"",directive.Alias?.Name.Identifier.ValueText));
        foreach (var node in unit.DescendantNodes())
        {
            if (calls && node is InvocationExpressionSyntax use)
            {
                var start=tree.GetLineSpan(use.Span).StartLinePosition;
                string receiver=use.Expression switch
                {
                    MemberAccessExpressionSyntax member=>member.Expression+"."+member.Name.Identifier.ValueText,
                    MemberBindingExpressionSyntax inner=>"?."+inner.Name.Identifier.ValueText,
                    GenericNameSyntax generic=>generic.Identifier.ValueText,
                    _=>use.Expression.ToString()
                };
                string parent=Parents(node);
                Calls.Add(new(start.Line+1,start.Character,receiver,parent.Length==0 ? "<module>" : parent));
            }
            if (calls && node is ParameterSyntax parameter) Parameters.Add(parameter.Identifier.ValueText);
            if (node is not MemberDeclarationSyntax and not LocalFunctionStatementSyntax) continue;
            SyntaxToken key;
            SyntaxTokenList modifiers;
            ParameterListSyntax? args=null;
            string kind="";
            switch(node)
            {
                case BaseTypeDeclarationSyntax type:
                    key=type.Identifier;
                    modifiers=type.Modifiers;
                    kind=type is TypeDeclarationSyntax t ? t.Keyword.Text+" " : "enum ";
                    args=(type as TypeDeclarationSyntax)?.ParameterList;
                    break;
                case MethodDeclarationSyntax fn:
                    key=fn.Identifier;
                    modifiers=fn.Modifiers;
                    args=fn.ParameterList;
                    break;
                case ConstructorDeclarationSyntax ctor:
                    key=ctor.Identifier;
                    modifiers=ctor.Modifiers;
                    args=ctor.ParameterList;
                    break;
                case LocalFunctionStatementSyntax function:
                    key=function.Identifier;
                    modifiers=function.Modifiers;
                    args=function.ParameterList;
                    break;
                case PropertyDeclarationSyntax prop:
                    key=prop.Identifier;
                    modifiers=prop.Modifiers;
                    break;
                case FieldDeclarationSyntax field when field.Modifiers.Any(SyntaxKind.ConstKeyword) ||
                    field.Modifiers.Any(SyntaxKind.StaticKeyword) && field.Modifiers.Any(SyntaxKind.ReadOnlyKeyword):
                    foreach (var variable in field.Declaration.Variables)
                        Add(variable.Identifier,field.Modifiers,variable.Initializer?.Value as LiteralExpressionSyntax);
                    continue;
                default: continue;
            }
            Add(key,modifiers);

            void Add(SyntaxToken identifier,SyntaxTokenList flags,LiteralExpressionSyntax? value=null)
            {
                string prefix=Parents(node);
                string name=prefix.Length==0 ? identifier.ValueText : prefix+"."+identifier.ValueText;
                string written=kind+name;
                if (args!=null) written+="("+string.Join(", ",args.Parameters.Select(a=>a.Identifier.Text+
                    (a.Default==null ? "" : "="+One(a.Default.Value.ToString()))))+")";
                else if (value!=null) written+=" = "+value;
                int first=Line(node.SpanStart),line=Line(identifier.SpanStart);
                var doc=Documentation(first,"///");
                if (kind!="" && Items.Count==0) About=doc;
                Items.Add(new(name,written,line,Line(node.Span.End-1),doc,flags.Any(SyntaxKind.PublicKeyword),
                    node is LocalFunctionStatementSyntax,kind!="",first));
            }
        }
    }
}
