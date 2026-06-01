import React, { Component } from "react";

export default class AppErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error, errorInfo) {
    console.error("TrueLens frontend failed to render.", error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <main className="grid min-h-screen place-items-center bg-gray-100 px-4">
          <section className="max-w-md rounded-md border border-red-200 bg-white p-6 shadow-sm">
            <h1 className="text-lg font-bold text-gray-950">
              TrueLens could not load
            </h1>
            <p className="mt-2 text-sm text-gray-600">
              Refresh the page. If the issue continues, check the frontend
              terminal for the first error message.
            </p>
          </section>
        </main>
      );
    }

    return this.props.children;
  }
}
