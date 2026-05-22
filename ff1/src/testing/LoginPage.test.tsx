import { render, screen, fireEvent } from "@testing-library/react";
import "@testing-library/jest-dom";
import LoginPage from "../Login";

describe("Login Page Tests", () => {
  test("Login form should be in the document", () => {
    render(<LoginPage />); // Render the Login Page

    const emailInput = screen.getByLabelText(/email/i);
    expect(emailInput).toBeInTheDocument();
  });

  test("Shows error when email is invalid", async () => {
    render(<LoginPage />);

    const emailInput = screen.getByLabelText(/email/i);
    const submitButton = screen.getByRole("button", { name: /Login/i });
    fireEvent.change(emailInput, { target: { value: "invalidEmail" } });
    fireEvent.submit(submitButton);

    // Debug the DOM to check if the error is rendered
    // screen.debug();

    expect(await screen.findByText("Enter a valid email")).toBeInTheDocument();
  });

  test("Show the error when the passwords doesn't match", () => {
    render(<LoginPage ison={true} />);
    const emailInput = screen.getByLabelText(/email/i);
    const password = screen.getAllByLabelText(/password/i)[0];
    const confirmPassword = screen.getAllByLabelText(/password/i)[1];
    const submitButton = screen.getByRole("button", {
      name: /Create Account/i,
    });
    fireEvent.change(emailInput, { target: { value: "test@example.com" } });
    fireEvent.change(password, { target: { value: "password123" } });
    fireEvent.change(confirmPassword, { target: { value: "password" } });
    fireEvent.click(submitButton);
    // screen.debug();
    expect(screen.queryByText("Passwords do not match")).toBeInTheDocument();
  });

  test("Allow to create the new accounts in the forms", () => {
    render(<LoginPage ison={true} />);
    const emailInput = screen.getByLabelText(/email/i);
    const password = screen.getAllByLabelText(/password/i)[0];
    const confirmPassword = screen.getAllByLabelText(/password/i)[1];
    const submitButton = screen.getByRole("button", {
      name: /Create Account/i,
    });
    fireEvent.change(emailInput, { target: { value: "test@example.com" } });
    fireEvent.change(password, { target: { value: "password123" } });
    fireEvent.change(confirmPassword, { target: { value: "password123" } });
    fireEvent.click(submitButton);
    expect(screen.queryByText("Enter a valid email")).not.toBeInTheDocument();
    expect(
      screen.queryByText("Password must be at least 6 characters")
    ).not.toBeInTheDocument();

    expect(
      screen.queryByText("Passwords do not match")
    ).not.toBeInTheDocument();
  });

  test("Allows form submission when valid email & password are entered", () => {
    render(<LoginPage />);

    const emailInput = screen.getByLabelText(/email/i);
    const passwordInput = screen.getByLabelText(/password/i);
    const submitButton = screen.getByRole("button", { name: /Login/i });

    fireEvent.change(emailInput, { target: { value: "test@example.com" } });
    fireEvent.change(passwordInput, { target: { value: "password123" } });
    fireEvent.click(submitButton);

    expect(screen.queryByText("Enter a valid email")).not.toBeInTheDocument();
    expect(
      screen.queryByText("Password must be at least 6 characters")
    ).not.toBeInTheDocument();
  });
});
