import { createServerFn } from '@tanstack/react-start';
import { z } from 'zod';
import { requireUser } from '@/lib/auth-middleware';

const payload = z.object({
  pinned_clips: z.array(z.object({
    content_hash: z.string().max(500), content_text: z.string().max(300000),
    content_html: z.string().max(300000).optional(), board: z.string().max(100).optional(),
    source_app: z.string().max(256).optional(), created_at: z.number(), item_type: z.string().max(32).optional()
  })).max(250),
  snippets: z.array(z.object({
    title:z.string().max(500), category:z.string().max(100).optional(), keyword:z.string().max(200).optional(),
    content:z.string().max(300000), updated_at:z.number()
  })).max(500)
});

export const saveShelf = createServerFn({ method:'POST' })
  .middleware([requireUser])
  .validator(payload)
  .handler(async ({data,context}) => {
    const text = JSON.stringify(data);
    if(text.length>500000 || !(data.pinned_clips.length || data.snippets.length)) throw new Error('Choose a nonempty shelf under 500,000 characters.');
    const table=context.getBase44().entities.VioletClipBackup;
    const [last]=await table.filter({created_by_id:context.user.id},'-saved_at',1);
    const record={payload_json:text,saved_at:Date.now()};
    if(last) await table.update(last.id,record);
    else await table.create(record);
    return {saved:true};
  });

export const loadShelf = createServerFn({method:'POST'})
  .middleware([requireUser])
  .handler(async ({context})=>{
    const [last]=await context.getBase44().entities.VioletClipBackup.filter({created_by_id:context.user.id},'-saved_at',1);
    return last ? payload.parse(JSON.parse(last.payload_json)) : null;
  });
