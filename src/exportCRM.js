export function exportPersona(persona) {
  const blob = new Blob(
    [JSON.stringify(persona, null, 2)],
    { type: "application/json" }
  );

  const url = URL.createObjectURL(blob);

  const a = document.createElement("a");
  a.href = url;
  a.download = "persona.json";
  a.click();

  URL.revokeObjectURL(url);
}
