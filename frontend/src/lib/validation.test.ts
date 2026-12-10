import { describe, expect, it } from "vitest";
import { validateReport } from "./validation";

describe("student report validation", () => {
  it("requires the API contract title, description and location bounds", () => {
    expect(validateReport({ title: " hi ", description: "too short", location_id: 0, category: "" })).toEqual({
      title: "Use 5 to 150 characters.",
      description: "Use 10 to 2,000 characters.",
      location_id: "Choose a location.",
      category: "Choose a concern category.",
    });
  });

  it("accepts valid trimmed report content", () => {
    expect(
      validateReport({
        title: "  Broken fan  ",
        description: "  The ceiling fan is no longer working.  ",
        location_id: 3,
        category: "appliance",
      }),
    ).toEqual({});
  });
});
