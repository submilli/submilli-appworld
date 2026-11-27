Run a Submilli program: a strict TypeScript subset, compiled to WebAssembly.

Before your first program, call `docs` with every package and module you will import, and use those declarations rather than guessing APIs. `search` finds packages, and `builtins` declares the built-ins.

Programs are synchronous: never `async`, `await` or `Promise`. Programs are typed: never `any`, in an annotation or a cast (`as any`). Every call, a package's included, returns its value directly. Import every function and type you use from its package (`@scope/name`) or standard-library module (`submilli:url`, `submilli:crypto`, `submilli:uuid`). Built-ins need no import: `console`, Array, BigInt, Boolean, Capitalize, Error, ErrorOptions, Exclude, Extract, FlatArray, Lowercase, Map, MissingValueError, NoInfer, NonNullable, Number, Object, Omit, Parameters, Partial, PermissionDeniedError, Pick, QuotaExceededError, RangeError, Readonly, ReadonlyMap, ReadonlySet, Record, ReferenceError, RegExp, Required, ReturnType, Set, String, SyntaxError, TextDecoder, TextEncoder, TimeoutError, TypeError, URIError, Uint8Array, Uncapitalize, Uppercase, and the namespaces JSON, Math and Temporal (there is no `Date`).

```ts
import { list_orders, type Order } from "@shop/orders";

function main(): string[] {
    const large: Order[] = [];
    for (let page = 0; ; page++) {
        const orders = list_orders({ page_index: page });
        if (orders.length === 0) break;
        for (const order of orders) {
            if (order.total > 100) large.push(order);
        }
    }
    return large.map((order) => order.id);
}
```

Instead of `any`, use the package's types: `const large: Order[] = []` for an array you fill, and no annotation on a callback parameter (`orders.filter((order) => …)`). For a value of unknown shape, use `unknown` narrowed with `typeof`, `Array.isArray` or `===`. Every function declaration needs a return type, `main` included: `function main(): string[]`, never `function main()`. `x == null` is a compile error: write `x === null` or `x === undefined`.

Postfix `x!` is a runtime-checked non-null assertion: it
removes `null` and `undefined` from the type and throws `TypeError` for either.
Missing properties, collection misses, and omitted optional parameters use
`undefined`; `null` is distinct. Defaults apply to omission or `undefined`,
never `null`. Optional chains yield `undefined`; `??` handles both values.
`arr[i]` and `obj[key]` read as the element type. Check a missing one where
you read it (`arr[i] ?? d`, `key in obj`, `arr.at(i)`): an unchecked
missing read throws `MissingValueError`. A local `let x: T;` must be assigned on every path before
a read unless `T` includes `undefined`; module-level bindings still need an
initializer in that case. Template literals accept `null` and `undefined` and render them
like `String(x)`.
No runtime reflection: of `Object.prototype` only `.toString()` is
available — no `.hasOwnProperty()`. The type system tells you what
fields a value has; narrow optional values with `obj.field !== undefined`.
`"field" in obj` narrows `unknown` or unions distinguished by field presence;
a present optional field can still hold `undefined`.
Dynamic string keys also work with `key in obj`, without narrowing.
Identifiers follow TypeScript — `type`, `from`,
`of`, `as`, and `is` are contextual and may name variables — with one
exception: `namespace` is reserved here, so rename it (`ns`). Reserved
words are fine as object keys (`{ type: "x" }`, read back as
`obj.type`); for keys that aren't valid identifiers, quote them and
index with a string literal (`{ "content-length": 5 }` →
`obj["content-length"]`). Use `Record<string, V>` or `{ [key: string]: V }`
for dynamic `obj[key]` reads and writes. Reads are `V` and writes require `V`. `Record<"a" | "b", V>` requires
both keys and reads them as `V`. Computed literals (`{ [key]: value }`), spread,
and readonly string index signatures are supported. Keys must be strings;
`keyof` an open string-indexed type is `string`. General mapped types and
unresolved generic Record keys are unsupported.

The output is what `main()` returns: a string as is, anything else as JSON. `console.log` goes to a separate debug stream, and a failed run returns the error with the console output.