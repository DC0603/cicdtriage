import { useState } from "react";
import { Button } from "@/components/ui/button";

const Index = () => {
  const [copied, setCopied] = useState(false);
  const docker = `docker build -t cicd-triage ./ai-triage\n` +
    `docker run -p 8000:8000 \\\n -e OPENAI_API_KEY=your_openai_key \\\n -e SLACK_WEBHOOK_URL=https://hooks.slack.com/services/... \\\n -e TEAMS_WEBHOOK_URL=https://outlook.office.com/webhook/... \\\n cicd-triage`;

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(docker);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {}
  };

  return (
    <main className="min-h-screen bg-background">
      <header className="container pt-20 pb-10 text-center">
        <h1 className="text-4xl md:text-6xl font-bold tracking-tight">
          CI/CD Auto-Triage Agent
        </h1>
        <p className="mt-4 text-lg text-muted-foreground max-w-2xl mx-auto">
          Detect, analyze logs with LLMs, suggest or auto-apply fixes, and notify teams via Slack/Teams.
        </p>
        <div className="mt-8 flex flex-col sm:flex-row gap-4 justify-center">
          <Button variant="hero" onClick={copy}>
            {copied ? "Copied!" : "Get Docker Command"}
          </Button>
          <a href="#setup">
            <Button variant="outline">Setup Guide</Button>
          </a>
        </div>
      </header>

      <section className="relative">
        <div className="absolute inset-0 -z-10 pointer-events-none">
          <div className="mx-auto h-64 w-3/4 rounded-[48px] bg-gradient-primary blur-3xl opacity-20" />
        </div>
        <div className="container grid md:grid-cols-3 gap-6 py-8">
          <article className="rounded-lg border bg-card p-6 shadow-sm">
            <h2 className="text-xl font-semibold">1. Detect Failures</h2>
            <p className="mt-2 text-muted-foreground">Integrates with Jenkins, GitHub Actions, and GitLab CI webhooks.</p>
          </article>
          <article className="rounded-lg border bg-card p-6 shadow-sm">
            <h2 className="text-xl font-semibold">2. Analyze & Root-Cause</h2>
            <p className="mt-2 text-muted-foreground">LLM-powered log analysis to pinpoint flaky tests, infra issues, or config errors.</p>
          </article>
          <article className="rounded-lg border bg-card p-6 shadow-sm">
            <h2 className="text-xl font-semibold">3. Fix or Suggest</h2>
            <p className="mt-2 text-muted-foreground">Plan actions: rerun with delay, rollback version, adjust YAML, or open a PR.</p>
          </article>
        </div>
      </section>

      <section id="setup" className="container py-12">
        <h2 className="text-2xl font-semibold">Run with Docker</h2>
        <p className="mt-2 text-muted-foreground">Expose port 8000 and provide your keys as environment variables.</p>
        <pre className="mt-4 rounded-lg border bg-muted p-4 text-sm overflow-auto">
          <code>{docker}</code>
        </pre>
        <div className="mt-6 grid md:grid-cols-3 gap-6">
          <article className="rounded-lg border bg-card p-6">
            <h3 className="font-semibold">GitHub Actions</h3>
            <p className="mt-2 text-muted-foreground">Add a webhook step to POST failure payload and logs to /webhooks/github/actions.</p>
          </article>
          <article className="rounded-lg border bg-card p-6">
            <h3 className="font-semibold">GitLab CI</h3>
            <p className="mt-2 text-muted-foreground">Send job failure details to /webhooks/gitlab/ci.</p>
          </article>
          <article className="rounded-lg border bg-card p-6">
            <h3 className="font-semibold">Jenkins</h3>
            <p className="mt-2 text-muted-foreground">Use a post-build step to POST console logs to /webhooks/jenkins.</p>
          </article>
        </div>
      </section>

      <footer className="container py-10 text-center text-sm text-muted-foreground">
        Production-ready Docker blueprint. Configure secrets via environment variables.
      </footer>
    </main>
  );
};

export default Index;
