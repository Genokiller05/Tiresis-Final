import { Injectable } from '@angular/core';

/**
 * Adaptador mínimo de eventos para la versión Railway/PostgreSQL.
 * Los datos del panel siempre se consultan por la API REST; este canal conserva
 * la interfaz que usan los componentes sin conectarse al proyecto Supabase viejo.
 */
class NoopRealtimeChannel {
  on(_event: string, _filter: unknown, _callback: (payload: unknown) => void): this {
    return this;
  }

  subscribe(callback?: (status: string, error?: Error) => void): this {
    queueMicrotask(() => callback?.('SUBSCRIBED'));
    return this;
  }

  unsubscribe(): Promise<string> {
    return Promise.resolve('ok');
  }

  presenceState(): Record<string, unknown> {
    return {};
  }
}

class RailwayDataClient {
  channel(_name: string): NoopRealtimeChannel {
    return new NoopRealtimeChannel();
  }

  removeChannel(channel: NoopRealtimeChannel): Promise<string> {
    return channel.unsubscribe();
  }
}

@Injectable({ providedIn: 'root' })
export class SupabaseService {
  private readonly railwayClient = new RailwayDataClient();

  get client(): RailwayDataClient {
    return this.railwayClient;
  }
}
