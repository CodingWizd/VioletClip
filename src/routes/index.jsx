import { useEffect, useRef } from "react";
import { createFileRoute } from "@tanstack/react-router";
import { useServerFn } from "@tanstack/react-start";
import { useAuth } from "@/lib/AuthContext";
import { saveShelf, loadShelf } from "@/lib/violet-backup";
import { mountShelf } from "@/lib/violet-shelf";
import "@/lib/violet-style.css";

export const Route = createFileRoute("/")({
  head: () => ({meta:[{title:"VioletClip · Clipboard & snippets"},{name:"description",content:"Keep clips and shortcuts together on a personal Violet Midnight shelf."}]}),
  component: VioletClip
});

function VioletClip() {
  const root = useRef(null);
  const auth = useAuth();
  const actions = useRef({});
  const save = useServerFn(saveShelf);
  const load = useServerFn(loadShelf);
  const owner = auth.user?.id || "local";
  useEffect(() => {
    actions.current = {save, load, login: auth.navigateToLogin};
  }, [save, load, auth]);
  useEffect(() => {
    if (auth.isLoadingAuth) return;
    return mountShelf(root.current, owner, actions);
  }, [auth.isLoadingAuth, owner]);
  return <div ref={root} className="min-h-screen bg-[#160E22] text-[#E3C8FA] antialiased">
    {auth.isLoadingAuth && <p className="p-8">Opening VioletClip…</p>}
  </div>;
}
