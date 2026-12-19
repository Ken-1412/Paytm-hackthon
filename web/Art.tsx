import React from "react";
const colors: Record<string, string> = {
  h: "#30243a",
  s: "#c4744e",
  f: "#ffa878",
  y: "#ffcc24",
  b: "#20355a",
  w: "#fff9e4",
  r: "#c64532",
  g: "#4ba99b",
};
const face = [
  "....hhhhhh....",
  "...hhhhhhhh...",
  "..hhhhhhhhhh..",
  "..hhhffhhhhh..",
  ".hhhfffffhhh..",
  ".hhfffffffhh..",
  ".hhfhfffhfhh..",
  ".shfffffffhs..",
  ".hhsffrffshh..",
  ".hhhsfffshhh..",
  ".hhggssggghh..",
  "..gggyyggggg..",
  ".ggggyygggggg.",
  "gggggyyggggggg",
];
function Sprite({ rows }: { rows: string[] }) {
  return (
    <>
      {rows.map((r, j) =>
        [...r].map((k, i) =>
          k === "." ? null : (
            <rect
              key={j * 50 + i}
              width="1"
              height="1"
              x={i}
              y={j}
              fill={colors[k]}
            />
          ),
        ),
      )}
    </>
  );
}
export function Tara() {
  return (
    <svg
      aria-hidden
      viewBox="0 0 14 14"
      width="64"
      height="64"
      shapeRendering="crispEdges"
    >
      <Sprite rows={face} />
    </svg>
  );
}
export function Landing() {
  return (
    <svg
      className="scene"
      role="img"
      aria-label="Student arriving at a riverside university in Germany"
      viewBox="0 0 240 108"
        preserveAspectRatio="xMidYMid slice"
      shapeRendering="crispEdges"
    >
      <rect width="240" height="108" fill="#83d4ed" />
      <circle cx="175" cy="30" r="17" fill="#ffe583" />
      {[
        [-10, 16],
        [84, 32],
        [199, 13],
        [135, 22],
      ].map(([x, y]) => (
        <path
          key={x}
          transform={"translate(" + x + " " + y + ")"}
          fill="#fff9e4"
          d="M0 6h6V3h7V0h11v3h5v3h9v3H0z"
        />
      ))}
      <path
        stroke="#fff9e4"
        strokeDasharray="3 3"
        fill="none"
        d="M0 36Q39 33 63 15"
      />
      <g transform="translate(57 7)">
        <path fill="white" d="M0 6h4l5 3 15-6h5v3L7 15H2z" />
        <path
          fill="#223359"
          d="M10 8L5 1h4l10 4zm5 3-1 8h4l4-11zM0 5h4l3 5H2z"
        />
      </g>
      <path
        fill="#61abb4"
        d="M0 65V43h20V33h10v8h14v5h27V36h9v7h31V32h12v12h52V36h43V26h8v13h14v26z"
      />
      {Array.from({ length: 14 }, (_, j) => {
        let h = 14 + ((j * 7) % 13);
        return (
          <g key={j} transform={"translate(" + j * 18 + " " + (67 - h) + ")"}>
            <rect
              width="17"
              height={h}
              fill={["#ffbf79", "#fff3c8", "#f78a57"][j % 3]}
            />
            <path fill="#a83a38" d="M-1 0L8-9 18 0Z" />
            {[2, 7, 12].map((a) => (
              <path
                key={a}
                transform={"translate(" + a + " 3)"}
                fill="#314966"
                d="M0 0h3v5H0zM0 8h3v4H0z"
              />
            ))}
          </g>
        );
      })}
      <g transform="translate(150 31)">
        <path fill="#f8db9c" d="M-26 13h66v24h-66z" />
        <path fill="#923844" d="M-28 14l5-9h58l7 9z" />
        <path fill="#ffefc6" d="M-3 0h16v37H-3z" />
        <path fill="#29445e" d="M-5 0L5-17 15 0ZM2 37v-9h6v9z" />
        <circle cx="5" cy="7" r="4" fill="#243654" />
        <path stroke="white" d="M5 4v3h2" />
        {[-22, -15, -8, 16, 23, 30].map((a) => (
          <rect key={a} x={a} y="18" height="12" width="4" fill="#385274" />
        ))}
      </g>
      <path fill="#36aabb" d="M0 68h240v30H0z" />
      {Array.from({ length: 49 }, (_, i) => (
        <rect
          key={i}
          x={(i * 37) % 240}
          y={70 + ((i * 7) % 22)}
          width={3 + (i % 10)}
          height="1"
          fill={i % 2 ? "#a3e8db" : "#318aaa"}
        />
      ))}
      <path
        fill="#384665"
        d="M0 65h108v5H93v12h-6V70H58v12h-6V70H22v12h-7V70H0zM0 94h240v14H0z"
      />
      {[2, 18, 214, 230].map((x) => (
        <g key={x} transform={"translate(" + x + " 92)"}>
          <path fill="#154756" d="M-3 3v-13h-8v-12h5v-11H6v9h5v17H3V3z" />
          <path fill="#37996f" d="M-9-14v-12h4v-9h9v12h2v5z" />
        </g>
      ))}
      <g transform="translate(59 42) scale(2)">
        <Sprite
          rows={[
            "....hhhhhh....",
            "...hhhhhhhh...",
            "..hhhhhhhhhh..",
            "..hhhhhhhhhf..",
            "..hhhhhhhhsf..",
            "...hhhhhhfff..",
            "....hhhhsss...",
            "...yyyyyyyyy..",
            "..ybbbbbbbbyy.",
            "..bbggggggbby.",
            "..bggggggggbyy",
            ".ybgbbbbbbgbyy",
            ".ybggggggggbyy",
            ".ybgbbbbbbgbyy",
            ".ybgbggggbgbyy",
            ".ybgbggggbgbsf",
            ".sbbbbbbbbbbs.",
            "..yyyyyyyyyy..",
            "...bbbbbbbb...",
            "...bbbbbbbb...",
            "...bbb..bbb...",
            "...bbb..bbb...",
            "...bbb..bbb...",
            "...bbb..bbb...",
            "...www..wwww..",
            "...hhh..hhhhh.",
          ]}
        />
        <path fill="#e65735" d="M14 17h7v8h-7z" />
        <path stroke="#392c3e" fill="none" d="M16 17v-3h3v3" />
      </g>
      <path fill="#f3ecda" d="M0 99h20v3h26v2h28v-2h38v-3h66v3h22v-3h40v9H0z" />
    </svg>
  );
}
