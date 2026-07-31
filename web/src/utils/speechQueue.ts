import type { SpeechRequest } from "../types/speech.types";

class SpeechQueue {
  private queue: SpeechRequest[] = [];

  private speaking = false;

  /**
   * Add a speech request.
   */
  enqueue(request: SpeechRequest): void {
    if (!request.text.trim()) {
      return;
    }

    this.queue.push(request);
  }

  /**
   * Get next speech request.
   */
  dequeue(): SpeechRequest | undefined {
    return this.queue.shift();
  }

  /**
   * View next speech request without removing it.
   */
  peek(): SpeechRequest | undefined {
    return this.queue[0];
  }

  /**
   * Remove all pending speech.
   */
  clear(): void {
    this.queue.length = 0;
  }

  /**
   * Queue contains items?
   */
  hasItems(): boolean {
    return this.queue.length > 0;
  }

  /**
   * Queue is empty?
   */
  isEmpty(): boolean {
    return this.queue.length === 0;
  }

  /**
   * Queue size.
   */
  size(): number {
    return this.queue.length;
  }

  /**
   * Update speaking state.
   */
  setSpeaking(value: boolean): void {
    this.speaking = value;
  }

  /**
   * Currently speaking?
   */
  isSpeaking(): boolean {
    return this.speaking;
  }
}

export default new SpeechQueue();